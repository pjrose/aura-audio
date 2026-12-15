// Synthetic time and sensor flags. No I/O except the test report.
#include "mock.hpp"
#include <cassert>
#include <cstdio>

#ifdef NDEBUG
#error Keep assertions enabled in this test
#endif

using namespace amp;
constexpr Timing fixture{650000, 500, 250000};

struct Rig {
    Time t{};
    Mock m{fixture};
    Coordinator host{1};

    Rig() {
        m.power = {true, true, true, true, true};
        for (auto& in : m.inputs) in = {true, true, true};
        host = Coordinator(m.connect(t));
        assert(exchange(Op::hello));
    }
    bool exchange(Op op, uint8_t mask=0, bool readback=false, bool key=false) {
        auto request = host.send(t, op, mask, readback);
        if (!request) return false;
        auto reply = m.receive(t, *request, key);
        return reply && host.accept(t, *reply);
    }
    void wait(Time delta) {
        while (delta > 100000) {
            t += 100000;
            assert(exchange(Op::heartbeat));
            delta -= 100000;
        }
        t += delta;
        assert(exchange(Op::heartbeat));
    }
    void permit() {
        assert(exchange(Op::state));
        assert(exchange(Op::permit_run, 3, true));
        assert(m.energized(0) && m.energized(1));
        assert(!host.may_ramp(t));
    }
    void start() {
        wait(500000);
        permit();
        wait(380000); // simulated U7 recovery
        for (auto& in : m.inputs) in.reset_high = in.fault_low = true;
        assert(exchange(Op::state));
        assert(!host.may_ramp(t));
    }
    void running() {
        start();
        for (auto& in : m.inputs) in.fault_low = false;
        wait(70);
        wait(fixture.settle_after_rise - 71);
        assert(!host.may_ramp(t));
        wait(1);
        assert(host.may_ramp(t));
    }
};

void codec() {
    const uint8_t vector[] = "123456789";
    assert(crc(vector, 9) == 0x29b1);
    Frame f = encode({Op::permit_run, 0x1234, 5, 7, 3});
    assert(f[4] == 0x34 && f[5] == 0x12);
    assert(decode(f.data(), f.size())->revision == 7);
    for (size_t n = 0; n < f.size(); ++n) assert(!decode(f.data(), n));
    assert(!decode(f.data(), f.size()+1));
    for (size_t bit = 0; bit < 8*f.size(); ++bit) {
        auto corrupt = f;
        corrupt[bit/8] ^= 1u << (bit%8);
        assert(!decode(corrupt.data(), corrupt.size()));
    }
}

void startup() {
    Rig r;
    r.wait(499999);
    assert(r.exchange(Op::state));
    assert(!r.exchange(Op::permit_run, 3, true));
    r.m.power.analog_settled = false;
    r.wait(1);
    assert(r.exchange(Op::state));
    assert(!r.exchange(Op::permit_run, 3, true));
    r.m.power.analog_settled = true;
    r.m.inputs[0].clip_otw_low = true;
    assert(r.exchange(Op::state));
    assert(!r.exchange(Op::permit_run, 3, true));
    r.m.inputs[0].clip_otw_low = false;
    assert(r.exchange(Op::state));
    assert(!r.exchange(Op::permit_run, 3, false));
    r.permit();
    r.wait(fixture.reset_rise_limit);
    assert(r.m.channel(1).history.cause == Cause::reset_stuck);

    Rig skew;
    skew.start();
    skew.m.inputs[0].fault_low = false;
    skew.wait(70);
    skew.wait(fixture.startup_fault_limit - 70);
    assert(skew.m.channel(1).history.cause == Cause::startup_fault);
    skew.wait(fixture.settle_after_rise);
    assert(skew.m.energized(0) && !skew.m.energized(1));
    assert(!skew.host.may_ramp(skew.t));

    Rig absent;
    absent.wait(500000);
    absent.permit();
    absent.m.inputs[0].reset_high = true;
    absent.wait(1);
    absent.wait(fixture.startup_fault_limit);
    assert(absent.m.channel(0).history.cause == Cause::startup_fault);

    Rig repeat;
    repeat.start();
    repeat.m.inputs[0].fault_low = false;
    repeat.wait(70);
    repeat.m.inputs[0].fault_low = true;
    repeat.wait(2);
    assert(repeat.m.channel(0).history.cause == Cause::fault);
}

void interlocks() {
    for (auto bit : {&Shared::aux_in, &Shared::supply_ok, &Shared::watchdog_ok, &Shared::source_pg}) {
        Rig r;
        r.start();
        r.m.power.*bit = false;
        // No tick or host command. Models the combinational portion only.
        assert(!r.m.energized(0) && !r.m.energized(1));
        r.m.tick(r.t);
        assert(r.m.channel(0).phase() == Phase::brownout_wait);
    }
    for (auto bit : {&Inputs::valid, &Inputs::rails_ok, &Inputs::thermal_ok, &Inputs::reset_high}) {
        Rig r;
        r.running();
        r.m.inputs[0].*bit = false;
        assert(!r.m.energized(0) && r.m.energized(1));
        assert(r.exchange(Op::state));
        assert(!r.host.may_ramp(r.t));
    }
    Rig r;
    r.running();
    r.m.inputs[0].clip_otw_low = true;
    assert(r.exchange(Op::state));
    assert(r.m.channel(0).history.cause == Cause::none);
    r.m.power.source_pg = false;
    assert(r.exchange(Op::state));
    assert(!r.host.may_ramp(r.t));
    for (auto& in : r.m.inputs) in.reset_high = in.clip_otw_low = false;
    r.m.power.source_pg = true;
    r.wait(1);
    r.wait(900000);
    r.m.power.source_pg = false;
    r.wait(1);
    r.m.power.source_pg = true;
    r.wait(1);
    r.wait(1499999);
    assert(r.exchange(Op::state));
    assert(!r.exchange(Op::permit_run, 3, true));
    r.wait(1);
    assert(!r.m.energized(0));
    r.permit();
}

void latching() {
    Rig r;
    r.running();
    r.m.inputs[0].fault_low = true;
    assert(!r.m.energized(0));
    assert(r.exchange(Op::state));
    assert(!r.host.may_ramp(r.t));
    assert(r.m.channel(0).history.cause == Cause::fault);
    assert(r.m.channel(1).phase() == Phase::running);
    for (auto& in : r.m.inputs) in.reset_high = in.fault_low = false;
    r.m.reboot(++r.t);
    r.host = Coordinator(r.m.connect(++r.t));
    assert(r.exchange(Op::hello));
    r.wait(800000);
    assert(r.exchange(Op::state));
    assert(!r.exchange(Op::clear_fault, 1));
    r.m.inputs[0].hardware_trip = true;
    assert(r.exchange(Op::state));
    assert(!r.exchange(Op::clear_fault, 1, false, true));
    r.m.inputs[0].hardware_trip = false;
    assert(r.exchange(Op::state));
    assert(r.exchange(Op::clear_fault, 1, false, true));
    assert(r.m.channel(0).history.count == 1);
    assert(!r.m.energized(0));
    assert(r.exchange(Op::state));
    assert(!r.exchange(Op::permit_run, 3, true));
    r.wait(1500000);
    assert(!r.m.energized(0));
    r.permit();
}

void link() {
    Rig r;
    r.running();
    auto request = *r.host.send(r.t, Op::heartbeat);
    auto reply = *r.m.receive(r.t, request);
    assert(r.host.may_ramp(r.t + freshness-1));
    assert(!r.host.may_ramp(r.t + freshness));
    assert(!r.host.accept(r.t + freshness, reply));
    assert(!r.m.receive(r.t + lease-1, request)); // duplicate cannot feed lease
    assert(!r.m.receive(r.t + lease, request));
    assert(!r.m.energized(0) && !r.m.energized(1));

    Rig stale;
    stale.wait(500000);
    assert(stale.exchange(Op::state));
    auto run = *stale.host.send(stale.t, Op::permit_run, 3, true);
    stale.m.inputs[1].rails_ok = false;
    auto rejected = stale.m.receive(++stale.t, run);
    assert(rejected && !stale.host.accept(stale.t, *rejected));
    assert(!stale.m.energized(0));
    stale.m.inputs[1].rails_ok = true;
    stale.host = Coordinator(stale.m.connect(++stale.t));
    assert(!stale.m.receive(stale.t, run));
    assert(stale.exchange(Op::hello));
    stale.wait(1800000);
    assert(!stale.m.energized(1));
    assert(!stale.exchange(Op::permit_run, 3, true)); // no new snapshot

    Rig raw;
    auto bypass = encode({Op::permit_run, 1, 2, 1, 3});
    auto nack = *raw.m.receive(raw.t, bypass);
    assert(decode(nack.data(), nack.size())->ack == 2);
    assert(!raw.m.receive(raw.t, bypass));

    Rig delayed;
    delayed.wait(500000);
    assert(delayed.exchange(Op::state));
    run = *delayed.host.send(delayed.t, Op::permit_run, 3, true);
    nack = *delayed.m.receive(delayed.t + freshness, run);
    assert(decode(nack.data(), nack.size())->ack == 2);
    assert(!delayed.m.energized(0));

    Rig replay;
    replay.running();
    request = *replay.host.send(replay.t, Op::state);
    auto old = *replay.m.receive(replay.t, request);
    assert(replay.host.accept(replay.t, old));
    request = *replay.host.send(replay.t, Op::state);
    replay.m.inputs[0].hardware_trip = true;
    reply = *replay.m.receive(replay.t, request);
    assert(!replay.host.accept(replay.t, old));
    assert(replay.host.accept(replay.t, reply));
    assert(!replay.host.may_ramp(replay.t));
    assert(replay.m.channel(0).history.cause == Cause::hardware);
}

void shutdown() {
    for (bool confirmed : {true, false}) {
        Rig r;
        r.running();
        r.host.begin_standby(r.t);
        assert(!r.host.may_ramp(r.t));
        assert(!r.host.standby_due(r.t + mute_timeout-1, false));
        r.wait(confirmed ? 100000 : mute_timeout);
        assert(r.host.standby_due(r.t, confirmed));
        assert(r.host.mute_missed() == !confirmed);
        assert(r.exchange(Op::request_standby));
        assert(!r.m.energized(0) && !r.m.energized(1));
        r.m.inputs[0].reset_high = false;
        r.wait(100);
        assert(r.m.channel(0).phase() == Phase::wait_power_stable);
        assert(r.m.channel(1).history.cause == Cause::reset_stuck);
    }
}

int main() {
    codec(); startup(); interlocks(); latching(); link(); shutdown();
    std::puts("PASS  synthetic AMP-01 codec, startup, interlocks, latch, link, standby");
}
