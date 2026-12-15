# AMP-01 • P0 offline protocol and coordinator

This is a deterministic in-process test fixture for [G11](../../aura-audio_software_spec.md). It does not connect to a mixer, serial port or GPIO. All events and timing limits are synthetic. See [the board study](../../hardware/AMP-01/README.md) for the separate hardware responsibilities.

Run `python hardware/AMP-01/tools/verify.py` at repository root for the full checks. A software-only run needs a C++17 compiler. From the same directory, for example on Linux, use the following.

    g++ -std=c++17 -Wall -Wextra -Werror -pedantic -O2 src/amp/test.cpp -o /tmp/amp01-test
    /tmp/amp01-test

## Wire fixture

[Mock and coordinator](mock.hpp) pass complete 37-byte frames. All integers are little endian. This draft tests length, version, CRC, session, ordering, a snapshot prerequisite and acknowledgement semantics before committing to a transport. Requests zero bytes 17–34. Every accepted request gets a correlated state response, including explicit rejection of a well-framed but unauthorized request.

| Byte offset | Field |
|---|---|
| 0–3 | 0xA1, version 1, total length 37, operation |
| 4, 8, 12 | u32 device session, strictly increasing request sequence starting at 1, observed state revision |
| 16–19 | Channel mask (bit 0 A, bit 1 B), qualified mask, READY mask, acknowledgement (1 accepted, 2 refused) |
| 20–23 | Phase A, phase B, first latched cause A, cause B. Enum order in [supervisor.hpp](../../hardware/AMP-01/firmware/supervisor.hpp) starts at zero. |
| 24–25 | Per-channel bits 0–6 in order. Valid, rails good, thermal safe, RESET high, FAULT asserted, CLIP_OTW asserted, hardware trip. Invalid input means all sensed values are unknown. |
| 26, 30 | u32 cumulative trip counts for A and B. The mock retains the last trip time locally. |
| 34 | Bits 0–4 in order. Auxiliary present, stored supply good, watchdog healthy, source PG, analog settled. |
| 35–36 | CRC-16/CCITT-FALSE over bytes 0–34, initial 0xFFFF, polynomial 0x1021, no reflection or final XOR. |

Operations 1–6 are `hello`, `state`, `heartbeat`, `permit_run`, `request_standby`, `clear_fault`. The fixture passes the new device session identity to the coordinator at connect. A missing reply or corrupt stream calls for a new session, never queued replay. Duplicates cannot extend a lease. CRC detects damage and does not authorize a command.

- Virtual time is monotonic in microseconds. The synthetic heartbeat lease is 300 ms. Both host state and an unconsumed control snapshot expire at 150 ms. Tests use heartbeats at most 100 ms apart. Only heartbeat renews the lease. In real equipment the independent watchdog must also cover an MCU halt.
- The host requires fresh, qualified state for both channels and verified XR18 mute before requesting run. Every permit or clear consumes the snapshot. The device compares revisions, so a status change invalidates prior authorization. A fresh permit is required after a drop. The host allows a gain ramp only while both observed channels are RUNNING and valid. No gain is written in the fixture.
- Simulated U7 readback has a 650 ms timeout. Tests exercise 380 ms recovery, a captured 70 µs pulse, a 500 µs startup qualification window and 250 ms settling after the actual reset rise. These values are test inputs. Every relevant edge must be delivered to the model. A real implementation needs independent hardware capture of pulses, retained trips, power-on short-check handling and physically validated timing.
- Standby starts a bounded simulated mixer mute. On readback or a 250 ms timeout the caller sends standby and records a missed readback. Repeated requests cannot extend that deadline. Standby in this fixture is all-source. Start a new session to resume. TV format or standby events have no direct reset interface.
- A serious fault survives simulated reboot. Clear requires a current snapshot, one inspected channel, healthy inputs, a released external trip source and a separate local authorization event. It always returns to inhibition. The software fixture never clears a physical latch.

[Tests](test.cpp) exercise frame corruption, ordering, stale response and permit rejection, brownout bounce, independent and shared inhibits, watchdog loss, failed startup qualification, stuck reset, latch history, mute timeout and the unmute prerequisite. The combinational gate model is a specification. Real hardware still needs to latch short events occurring between samples and prove the disconnected-harness behavior.

**Before a production implementation** resolve device identity, session uniqueness across power loss and wrap, byte-stream framing and resynchronization, calibrated numeric telemetry, explicit fault events with timestamps, persistent history, config integrity, watchdog progress, physical key capture and measured timing. The polling fixture uses status and counters instead of a second asynchronous event stream. No autonomous mode. The OSC adapter, gain ramp, application integration and real board support are outside P0.
