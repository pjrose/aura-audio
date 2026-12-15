#pragma once
// P0 in-memory serial fixture. No serial port or mixer backend.
#include "../../hardware/AMP-01/firmware/supervisor.hpp"
#include <array>
#include <cstddef>
#include <optional>

namespace amp {
enum class Op : uint8_t { hello = 1, state, heartbeat, permit_run, request_standby, clear_fault };
struct Message {
    Op op{};
    uint32_t session{}, seq{}, revision{};
    uint8_t mask{}, qualified{}, ready{}, ack{};
    Phase phase[2]{};
    Cause cause[2]{};
    uint8_t raw[2]{};
    uint32_t count[2]{};
    uint8_t shared{};
};
using Frame = std::array<uint8_t, 37>;

inline uint16_t crc(const uint8_t* data, size_t length) {
    uint16_t c = 0xffff;
    for (size_t i = 0; i < length; ++i) {
        c ^= uint16_t(data[i]) << 8;
        for (int j = 0; j < 8; ++j)
            c = uint16_t((c << 1) ^ ((c & 0x8000) ? 0x1021 : 0));
    }
    return c;
}
inline Frame encode(const Message& m) {
    Frame b{0xa1, 1, uint8_t(Frame{}.size()), uint8_t(m.op)};
    auto word = [&](size_t i, uint32_t n) {
        for (int j = 0; j < 4; ++j) b[i+j] = uint8_t(n >> (8*j));
    };
    word(4, m.session); word(8, m.seq); word(12, m.revision);
    b[16] = m.mask; b[17] = m.qualified; b[18] = m.ready; b[19] = m.ack;
    for (int i = 0; i < 2; ++i) {
        b[20+i] = uint8_t(m.phase[i]); b[22+i] = uint8_t(m.cause[i]);
        b[24+i] = m.raw[i]; word(26+4*i, m.count[i]);
    }
    b[34] = m.shared;
    auto c = crc(b.data(), 35);
    b[35] = uint8_t(c); b[36] = uint8_t(c >> 8);
    return b;
}
inline std::optional<Message> decode(const uint8_t* b, size_t len) {
    if (len != Frame{}.size() || b[0] != 0xa1 || b[1] != 1 || b[2] != len ||
        b[3] < 1 || b[3] > uint8_t(Op::clear_fault) ||
        crc(b, 35) != (b[35] | (b[36] << 8))) return {};
    auto word = [&](size_t i) {
        uint32_t n = 0;
        for (int j = 0; j < 4; ++j) n |= uint32_t(b[i+j]) << (8*j);
        return n;
    };
    Message m{Op(b[3]), word(4), word(8), word(12), b[16], b[17], b[18], b[19]};
    for (int i = 0; i < 2; ++i) {
        m.phase[i] = Phase(b[20+i]); m.cause[i] = Cause(b[22+i]);
        if (m.phase[i] > Phase::fault_latched || m.cause[i] > Cause::temperature) return {};
        m.raw[i] = b[24+i]; m.count[i] = word(26+4*i);
    }
    m.shared = b[34];
    return m;
}

// All timing here is synthetic. Control frames cannot themselves create a healthy rail.
constexpr Time lease = 300000, freshness = 150000, mute_timeout = 250000;
class Mock {
    Timing timing_;
    Channel channels_[2]{};
    uint32_t session_{}, seq_{}, revision_{1}, snapshot_{};
    Time last_beat_{}, snapshot_at_{};
    bool online_{}, hello_{};
    void stop(Time now) {
        for (auto& c : channels_) c.stop(now);
        snapshot_ = 0;
        ++revision_;
    }
    Message status() const {
        Message s{};
        s.shared = power.aux_in | power.supply_ok << 1 | power.watchdog_ok << 2
                 | power.source_pg << 3 | power.analog_settled << 4;
        for (int i = 0; i < 2; ++i) {
            const auto& c = channels_[i];
            const auto& a = inputs[i];
            s.phase[i] = c.phase();
            s.cause[i] = c.history.cause;
            s.count[i] = c.history.count;
            s.raw[i] = a.valid | a.rails_ok << 1 | a.thermal_ok << 2 | a.reset_high << 3
                     | a.fault_low << 4 | a.clip_otw_low << 5 | a.hardware_trip << 6;
            if (c.qualified(power, a)) s.qualified |= 1 << i;
            if (c.phase() == Phase::running && c.loop(power, a)) s.ready |= 1 << i;
        }
        return s;
    }
    Frame observed_{};
public:
    Shared power{};
    Inputs inputs[2]{};
    explicit Mock(Timing cfg) : timing_(cfg) {}
    const Channel& channel(int i) const { return channels_[i]; }
    bool energized(int i) const { return channels_[i].loop(power, inputs[i]); }
    void tick(Time now) {
        if (online_ && (now - last_beat_ >= lease || !power.watchdog_ok || !power.supply_ok)) {
            online_ = false;
            stop(now);
        }
        for (int i = 0; i < 2; ++i) channels_[i].tick(now, timing_, power, inputs[i]);
        const Frame current = encode(status());
        if (observed_ != current) {
            ++revision_;
            observed_ = current;
        }
    }
    uint32_t connect(Time now) {
        // Simulate a new device-issued nonce. Never accept a host-selected session.
        stop(now);
        tick(now);
        seq_ = 0; hello_ = false; online_ = true;
        last_beat_ = now;
        return ++session_;
    }
    void reboot(Time now) {
        online_ = false;
        for (auto& c : channels_) {
            auto memory = c.history;
            c = Channel{};
            c.history = memory;
        }
        tick(now);
    }
    std::optional<Frame> receive(Time now, const Frame& bytes, bool local_key_edge = false) {
        tick(now); // expire BEFORE accepting even a syntactically valid heartbeat
        const auto req = decode(bytes.data(), bytes.size());
        if (!req || !online_ || req->session != session_ || !req->seq ||
            req->seq != seq_ + 1 || req->ack || req->mask > 3 ||
            (req->op == Op::hello) == hello_) return {};
        for (size_t i = 17; i < 35; ++i) if (bytes[i]) return {};
        seq_ = req->seq;
        bool ok = true;
        switch (req->op) {
        case Op::hello: hello_ = true; break;
        case Op::state:
            snapshot_ = revision_;
            snapshot_at_ = now;
            break;
        case Op::heartbeat: last_beat_ = now; break;
        case Op::request_standby: stop(now); break;
        case Op::permit_run:
        case Op::clear_fault: {
            ok = req->mask && snapshot_ && req->revision == revision_ && snapshot_ == revision_
                && now - snapshot_at_ < freshness;
            snapshot_ = 0;
            if (ok && req->op == Op::permit_run) {
                ok = (status().qualified & req->mask) == req->mask;
                if (ok) for (int i = 0; i < 2; ++i)
                    if (req->mask & (1 << i)) channels_[i].arm(now, power, inputs[i]);
            } else if (ok) {
                // One inspected channel per physical authorization, never a blanket clear.
                int i = req->mask == 1 ? 0 : 1;
                ok = req->mask != 3 && channels_[i].clear(now, power, inputs[i], local_key_edge);
            }
            break;
        }
        }
        tick(now);
        auto reply = status();
        reply.op = req->op; reply.session = session_; reply.seq = seq_;
        reply.revision = revision_; reply.mask = req->mask; reply.ack = ok ? 1 : 2;
        return encode(reply);
    }
};

class Coordinator {
    uint32_t session_, seq_{}, revision_{};
    Time sent_{}, observed_{}, stop_at_{};
    bool pending_{}, authorized_{}, stopping_{}, valid_{}, ready_{}, mute_timeout_seen_{};
    Op expected_{};
    uint8_t mask_{}, qualified_{};
public:
    explicit Coordinator(uint32_t session) : session_(session) {}
    bool fresh(Time now) const { return valid_ && now - observed_ < freshness; }
    bool may_ramp(Time now) const {
        return authorized_ && !stopping_ && fresh(now) && ready_;
    }
    void begin_standby(Time now) {
        if (!stopping_) stop_at_ = now;
        stopping_ = true;
        authorized_ = false;
    }
    bool standby_due(Time now, bool muted) {
        if (!stopping_) return false;
        if (!muted && now - stop_at_ >= mute_timeout) mute_timeout_seen_ = true;
        return muted || mute_timeout_seen_;
    }
    bool mute_missed() const { return mute_timeout_seen_; }
    std::optional<Frame> send(Time now, Op op, uint8_t mask=0, bool mute_readback=false) {
        if (pending_) return {};
        if (op == Op::permit_run && (mask != 3 || stopping_ || !mute_readback ||
                                    !fresh(now) || qualified_ != 3 || expected_ != Op::state)) return {};
        if (op == Op::request_standby) begin_standby(now);
        if (!fresh(now)) authorized_ = false;
        pending_ = true;
        expected_ = op; sent_ = now; mask_ = mask;
        return encode(Message{op, session_, ++seq_, revision_, mask});
    }
    bool accept(Time now, const Frame& bytes) {
        auto m = decode(bytes.data(), bytes.size());
        if (!pending_ || !m || m->session != session_ || m->seq != seq_ ||
            m->op != expected_ || m->mask != mask_ || now - sent_ >= freshness ||
            (m->ack != 1 && m->ack != 2)) return false;
        pending_ = false; valid_ = true; observed_ = sent_;
        revision_ = m->revision; qualified_ = m->qualified;
        if (m->ack != 1) authorized_ = false;
        if (m->op == Op::permit_run) authorized_ = m->ack == 1;
        ready_ = m->ready == 3 && m->shared == 31;
        for (int i = 0; i < 2; ++i) {
            if (m->cause[i] != Cause::none ||
                (m->phase[i] != Phase::starting && m->phase[i] != Phase::running))
                authorized_ = false;
            if (m->phase[i] != Phase::running || (m->raw[i] & 0x5f) != 0x0f)
                ready_ = false;
        }
        return m->ack == 1;
    }
};
} // namespace amp
