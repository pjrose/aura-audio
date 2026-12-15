#pragma once
// P0 event model. No GPIO, interrupts, board timings, or hardware driver.
#include <stdint.h>

namespace amp {
using Time = uint64_t; // monotonic microseconds

enum class Phase : uint8_t {
    inhibited, wait_power_stable, wait_source_ready, starting, running,
    stopping, brownout_wait, fault_latched
};
enum class Cause : uint8_t {
    none, hardware, fault, reset_stuck, reset_lost, startup_fault, temperature
};

// The test fixture supplies limits. Zero is deliberately unusable.
struct Timing {
    Time reset_rise_limit, startup_fault_limit, settle_after_rise;
    bool valid() const {
        return reset_rise_limit && startup_fault_limit && settle_after_rise > startup_fault_limit;
    }
};
struct Inputs {
    bool rails_ok{}, valid{}, thermal_ok{}, reset_high{}, fault_low{}, clip_otw_low{};
    bool hardware_trip{}; // independent sticky input, including pulses between samples
};
struct Shared {
    bool aux_in{}, supply_ok{}, watchdog_ok{}, source_pg{}, analog_settled{};
    bool good() const { return aux_in && supply_ok && watchdog_ok && source_pg; }
};
struct Retained {
    Cause cause{};
    uint32_t count{};
    Time last_trip{};
};

class Channel {
    Phase phase_ = Phase::inhibited;
    Time since_{}, rise_{};
    bool recovering_{}, released_{}, saw_fault_{}, cleared_{};

    void enter(Phase next, Time now) {
        phase_ = next;
        since_ = now;
    }
    void latch(Cause reason, Time now) {
        if (history.cause == Cause::none) {
            history.cause = reason;
            history.last_trip = now;
            ++history.count;
        }
        enter(Phase::fault_latched, now);
    }

public:
    Retained history{}; // supplied across mock MCU resets, not a persistence implementation
    Phase phase() const { return phase_; }
    bool requested() const { return phase_ == Phase::starting || phase_ == Phase::running; }

    // Model the separate AND gate. Real hardware must act while software is halted.
    bool loop(const Shared& s, const Inputs& in) const {
        return requested() && s.good() && in.valid && in.rails_ok && in.thermal_ok
            && !in.hardware_trip && history.cause == Cause::none
            && (phase_ != Phase::running || (in.reset_high && !in.fault_low));
    }
    bool qualified(const Shared& s, const Inputs& in) const {
        return phase_ == Phase::wait_source_ready && s.good() && s.analog_settled
            && in.valid && in.rails_ok && in.thermal_ok && !in.hardware_trip
            && !in.reset_high && !in.fault_low && !in.clip_otw_low;
    }
    void arm(Time now, const Shared& s, const Inputs& in) {
        if (!qualified(s, in)) return;
        released_ = saw_fault_ = cleared_ = false;
        enter(Phase::starting, now);
    }
    void stop(Time now) {
        if (requested()) enter(Phase::stopping, now);
    }
    bool clear(Time now, const Shared& s, const Inputs& in, bool inspected) {
        if (!inspected || phase_ != Phase::fault_latched || !s.good() || !in.valid ||
            !in.rails_ok || !in.thermal_ok || in.reset_high || in.fault_low ||
            in.clip_otw_low || in.hardware_trip) return false;
        history.cause = Cause::none;
        recovering_ = true;
        enter(Phase::inhibited, now);
        return true;
    }
    void tick(Time now, const Timing& cfg, const Shared& s, const Inputs& in) {
        if (history.cause != Cause::none) return enter(Phase::fault_latched, now);
        if (in.hardware_trip) return latch(Cause::hardware, now);
        if (in.valid && !in.thermal_ok) return latch(Cause::temperature, now);
        if (phase_ == Phase::running && in.valid && in.fault_low) return latch(Cause::fault, now);
        if (!s.good() || !in.valid || !in.rails_ok) {
            recovering_ = true;
            return enter(Phase::brownout_wait, now);
        }
        if (!cfg.valid()) return enter(Phase::inhibited, now);
        if (phase_ == Phase::stopping && in.reset_high) {
            if (now - since_ >= 100) latch(Cause::reset_stuck, now);
            return;
        }
        if (phase_ == Phase::brownout_wait || phase_ == Phase::inhibited || phase_ == Phase::stopping) {
            enter(Phase::wait_power_stable, now);
        }
        if (phase_ == Phase::wait_power_stable) {
            if (in.reset_high) return latch(Cause::reset_stuck, now);
            if (now - since_ < (recovering_ ? 1500000u : 500000u)) return;
            recovering_ = false;
            enter(Phase::wait_source_ready, now);
        }
        if (phase_ == Phase::wait_source_ready) {
            if (in.reset_high) return latch(Cause::reset_stuck, now);
            if (in.fault_low) return latch(Cause::fault, now);
            return;
        }
        if (!s.analog_settled) return stop(now);
        if (phase_ == Phase::running) {
            if (!in.reset_high) latch(Cause::reset_lost, now);
            return;
        }
        if (phase_ != Phase::starting) return;
        if (!released_) {
            if (in.clip_otw_low) return latch(Cause::startup_fault, now);
            if (now - since_ >= cfg.reset_rise_limit) return latch(Cause::reset_stuck, now);
            if (!in.reset_high) {
                if (in.fault_low) latch(Cause::fault, now);
                return;
            }
            rise_ = now; // observed edge, not command time
            released_ = true;
        }
        if (!in.reset_high) return latch(Cause::reset_lost, now);
        // Require a captured low then a high within the one-shot window.
        // Any second falling edge is an operational fault, even during precharge.
        if (!cleared_ && now - rise_ >= cfg.startup_fault_limit)
            return latch(Cause::startup_fault, now);
        if (in.fault_low) {
            if (cleared_) return latch(Cause::fault, now);
            saw_fault_ = true;
        } else if (saw_fault_) {
            cleared_ = true;
        }
        if (cleared_ && now - rise_ >= cfg.settle_after_rise) {
            if (in.clip_otw_low) return latch(Cause::startup_fault, now);
            enter(Phase::running, now);
        }
    }
};
} // namespace amp
