# AMP-01 — Dual TPA3255EVM supervision and anti-pop protection

Revision 0.1 · 2026-12-13 · Engineering requirements; not a finished circuit or a fabrication release.

## 1. Objective and scope

Retain both existing TI TPA3255EVM boards, their external power supplies, XR18 analog output path, and MartinLogan speakers. Eliminate or materially suppress the reported loud pops on startup, shutdown, brownout and fault recovery. Provide independent local protection, coordinated standby and useful diagnostics to Aura Audio on the NXP FRDM-IMX8MPLUS. One supervisor shall cover both EVMs; a shared PCB with two separately protected interfaces is preferred unless measured grounding or supply domains require separate modules. No new high-power amplifier design. No changes to the analog signal path unless measurements show reset sequencing alone is insufficient. Do not put amplifier power supervision on AFP-01: the USB front panel is only a status/control client.

Scope is low-voltage DC circuitry. Keep existing certified AC/DC supplies and protective earth arrangements; do not route mains on AMP-01. XRPS-01 is a separate project and may eventually expose a wired power-good signal, but AMP-01 must not assume that replacement exists. Do not modify the XR18 or EVMs irreversibly without owner approval. Powered subwoofer protection is separate: characterize its behavior, mute its XR18 feed during planned transitions, and do not claim hardware anti-pop protection for its internal amplifier unless a compatible interface is separately validated.

## 2. Known evidence and unresolved hardware facts

TI TPA3255 datasheet SLASEA8A, sections 11.2–11.3 and Figure 32: TI recommends maintaining active-low RESET for at least 250 ms following PVDD turn-on and using RESET during power-down for controlled output ramp-down. Figure 32 depicts a normal brief active-low FAULT after RESET release, and approximately 200 ms input precharge before the output ramp. These are datasheet behaviors, not measured timing on the installed EVMs. Do not confuse startup FAULT with a latched operational fault. The chip's protection functions must remain intact.

TI TPA3255EVM guide SLOU441, revision A schematic Figure 7, p.19: reset supervisor U7 TPS3802K33DCKR, manual switch S1, RESET-SW, RESET, FAULT and CLIP_OTW nets; PVDD and local supply circuitry are shown. Inspect the actual revision and trace the circuitry, including any zero-ohm links, pull-ups, switch connections and optional parts. The exact safe external control point is not established: RESET may be actively driven by U7. Never connect another push-pull driver or blindly pull down a driven output. Prefer a documented/verified manual-reset input or appropriate non-contentious interface retaining the original supervisor. Read the matching U7 datasheet and calculate logic/threshold margins. Do not power external loads from TPA3255 internal DVDD/AVDD regulators.

Before schematic freeze, record:

- EVM part/revision, photographs of both sides, jumpers (BTL/PBTL/SE), RESET switch wiring, accessible nodes and connector polarity. Verify actual speaker wiring; no assumed 48 V or mono topology.
- Each power supply model, nominal/min/max output, current limit, remote enable/PGOOD if any, common or independent returns, load and turn-off waveforms.
- XR18 original PSU revision and available safe low-voltage rail sense points or externally provided early power-good signal. Characterize analog output behavior while rails decay; OSC availability alone is not evidence of safe analog power.
- Existing amplifier input reference/grounding and speaker differential output behavior, existing chassis/earth bonding, available space, cables, mounting and thermal environment.
- Capture baseline startup/shutdown transients with speakers disconnected and suitable dummy loads before changing hardware. Determine whether the source is amplifier rail collapse, XR18 analog instability, fault restart, or multiple causes.

If a safe reset interface, adequate early warning or sufficient rail hold-up cannot be proven, stop before connecting to speakers. Document the blocker, do not assume a fix.

## 3. Required architecture and safety priorities

```
                 NXP (coordination, OSC, diagnostics)
                      | isolated/differential link as needed
                      v
XR18 source power-good ---> AMP-01 local MCU + watchdog
                             |      ^ per-EVM telemetry
      independent hardware   |      |  FAULT / CLIP_OTW / temperature
      early-warning inputs --> interlock + fault latch + reset timing
                                  |                  |
                           EVM A reset/mute   EVM B reset/mute
                                  |                  |
                        Existing stereo amp    Existing center amp
```

Safety priority: hardware rail/fault interlock > local supervisor fault latch/watchdog > valid host permit and standby policy > source/volume UI. Hardware must inhibit output even when NXP, AFP-01, USB, Ethernet or MCU firmware are unavailable. No web service or OSC packet is in the emergency path. The MCU cannot override a hardware inhibit. Any unpowered/booting/disconnected supervisor or uncontrolled interface must fail to a safe inhibited state while the EVM is powered; demonstrate this electrically, including disconnected harnesses. Preserve manual emergency reset. The physical encoder and CEC are requests, not hardwired power switches.

Monitor per EVM: actual PVDD, 12 V gate/analog supply and other relevant supply-good signals based on schematic; FAULT and CLIP_OTW; heatsink temperature. Monitor the upstream XR18 analog-path power-good/early-warning signal, preferably before analog rails go out of regulation. When needed, evaluate +/-15 V rail supervision and power-good on the existing PSU without entering mains areas. If negative rail sensing is required, use an appropriately rated, correctly referenced circuit; do not connect a negative rail directly to MCU inputs. Respect power-domain isolation, voltage limits, return currents and sequencing. Provide protected inputs and output drivers that cannot backfeed unpowered electronics. Keep high-current speaker and PVDD load currents off this PCB in V1; any optional current measurement must be separately rated and validated. No unsafe modification of protective earth.

Use hardware comparators/supervisors with tolerance, noise filtering, hysteresis, defined startup state and independent fault logic. Select thresholds from worst-case rail measurements and component limits; do not choose generic 48 V thresholds or wait until UVLO. Derive required warning margin from measured collapse time under realistic loads plus reset/mute response and shutdown ramp; validate that logic AND relevant amplifier rails survive long enough. Supervisor hold-up alone is insufficient. Provide independent low-voltage supply with appropriate ORing/hold-up and fail-safe behavior during abrupt loss. Avoid false trips during normal music load peaks; protection dominates availability. No dependence on the NXP USB supply for emergency operation.

## 4. State machine and sequencing

States per EVM: INHIBITED, WAIT_POWER_STABLE, WAIT_SOURCE_READY, STARTING, RUNNING, STOPPING, BROWNOUT_WAIT, FAULT_LATCHED. Implement shared source-power interlock plus independent per-EVM status/permit; shared failures inhibit both. Never automatically re-enable after an unexplained serious fault. Monitor watchdog and MCU supply; unpowered hardware must remain safe. Latch fault cause and capture event counters; differentiate normal startup/intentional reset status from actual fault. Implement bounded startup fault qualification only where TI specifies expected behavior: the hardware voltage interlock and all independent critical protections remain active. If FAULT fails to clear within experimentally justified timeout, inhibit and latch, not retry indefinitely. CLIP_OTW is a combined indication; do not invent separate clipping/thermal diagnoses from it alone.

Planned startup: maintain hardware reset; set XR18 outputs to verified muted/safe state, confirm source power stable and analog settling; require host permit if supervised mode is enabled; hold reset for TI minimum and validated additional settling; release via verified interface; verify expected FAULT transition and precharge/ramp completion; report READY only when truly safe; host applies a bounded gain ramp to requested level. Do not reset EVMs or close USB for ordinary TV input format changes. No requirement to cycle amps on every TV standby: keep them enabled when BT/mic are active and choose a configurable inactivity timeout only after validation. Default source policy is explicit (TV off is not all-source standby).

Planned shutdown: ramp down/mute XR18 outputs and verify acknowledgement within a bounded interval; assert EVM RESET locally while rails stable; only then disable remote-enabled supply if applicable. Missing OSC ACK is not a reason to leave unsafe outputs active: assert hardware reset and record failure. Sudden power loss: hardware early warning immediately inhibits EVM without waiting for MCU or host; optional input mute if testing establishes need; keep reset asserted across bounce/restart; requalify stable rails and source state before re-enable. If the needed warning/hold-up cannot be achieved, evaluate independently rated differential input mute or speaker disconnect as a separate design. Do not call this a guaranteed zero-pop or DC protection circuit until verified.

Host loss: default supervised mode expires the remote run permit on loss of the local supervisor-control heartbeat; re-enable requires fresh state and qualification. Thus an NXP failure may mute the EVMs in supervised mode, even if the XR18 analog mic works internally. A deliberately enabled, separately validated autonomous local mode may preserve microphone/music with healthy source power and hardware protection; it must not defeat latching or restore stale commands. Network/router/browser loss must not break local heartbeat. Host software must never be the sole safety authority. Emergency power failure/faults inhibit without waiting for heartbeat expiry.

## 5. Initial quantitative requirements (engineering targets, not tested results)

| Item | Target / verification |
|---|---|
| Early-warning detection | <100 us from valid threshold crossing; measure worst case including filtering |
| Reset assertion | <100 us from hardware detection to confirmed reset level at each EVM |
| Shutdown margin | Warning-to-unsafe-rail interval exceeds actual reset/ramp completion with documented tolerance under worst load; if not, change design |
| Supervisor hold-up | >=500 ms after loss of input, if required; prove with load/tolerance/aging; separately verify amp and mixer rails |
| Initial power qualification | >=500 ms stable rails, at least TI 250 ms since PVDD applied, and verified XR18 settling |
| Reset release to READY | Measured precharge + output ramp + fault qualification; no premature enable |
| Normal software unmute | >=100 ms controlled gain ramp, tunable after testing |
| Brownout recovery | >=1 s stable power before requalification; no chatter |
| Serious fault | Immediate safe inhibit and latched reason; deliberate admin/manual clear after inspection and healthy conditions |
| Power-cycle pops | No audible artifacts in final owner test; capture objective differential peak, duration, DC, filtered energy vs baseline; define numeric limit before fabrication acceptance with owner and actual load/speaker data |
| Added noise/THD | No measurable material degradation versus baseline at agreed analyzer bandwidth and load |

Do not equate a microsecond reset command with complete amplifier shutdown. Do not promise survival of arbitrary hardware failures. Numeric thresholds and timing values beyond datasheet minimums are provisional.

## 6. Hardware implementation study / preliminary BOM

Prefer minimum complexity that meets measured failure modes. First consider hardware-only supervisor/reset interlock plus a small MCU for telemetry; do not add unnecessary switching in audio lines. Compare single-board dual channel vs per-EVM interfaces if ground domains differ. MCU candidates RP2040/RP2350 module or equivalent; comparator candidate TLV1704; reset supervisor candidate TPS3808; appropriate voltage reference, protected divider, hysteresis, hold-up/regulator, isolated or differential serial interface, fault/reset drivers, connectors, test points and temperature sensors. INA228 is optional supply-current telemetry, not protection; verify common-mode voltage, shunt rating and wiring, or omit to keep load currents off board. All are study candidates, not released BOM. Calculate worst-case divider power, comparator common-mode, supply transient ratings, input leakage, logic thresholds and fault states. Choose watchdog independent of MCU execution. Decide external power fail indication based on actual PSU interfaces. Prefer documented interface with no changes to amplifier signal path.

If reset sequencing alone leaves unsafe transients, study fail-safe differential analog mute upstream of EVM and/or a properly rated two-pole speaker disconnect for each BTL output. Neither BTL speaker terminal may be treated as signal ground. Check any proposed disconnect's ratings for load current, DC fault interruption, opening time and fault energy; never use generic ground-referenced protection modules. No speaker relay by default; no forced real short, overvoltage or destructive test on installed amplifiers. Use dummy loads, controlled fault emulation and owner approval. No grounded oscilloscope clip on either floating BTL output; use suitably rated differential probe and safe bench equipment. Remove power and verify stored-energy discharge before rewiring. Do not work on energized mains.

KiCad deliverables: schematic, PCB, symbols/footprints and 3D models, exact sourced BOM, calculations, ERC/DRC, power/fault truth table, connector drawing with actual pinouts, assembly notes, harness drawings, test points, firmware, mechanical fit and actual renders, test report, Gerbers only after required pre-fab gates. Prefer four layers with continuous reference plane within each non-isolated domain; preserve isolation gaps, keep switching/high-current wiring away from analog path, protect cabling, secure board/harness in chassis. Verify thermal and EMC behavior; avoid ground loops and accidental chassis connections. No fabrication or purchasing without owner approval.

## 7. Firmware and host integration contract

Use deterministic local MCU firmware (C/C++ SDK, pinned build). Hardware protection works with firmware halted; MCU implements qualification, command authorization, telemetry, event log and safe sequencing. Timebase monotonic; watchdog validates real progress. Nonvolatile settings validated with bounds and CRC/version; default inhibited on corrupt config. Test boot/reset during fault and stale host commands. No dependency on AFP-01, web, or Linux to execute emergency reset.

Preferred dedicated wired serial link from NXP header (UART with verified voltage/ground compatibility, isolated RS-485 where needed); choose after pin and cable study. No need to consume third USB data port. Protocol must be independent of front-panel USB and shared audio transport. Use versioned framed messages, checksum/CRC, length bounds, session and sequence IDs, freshness/heartbeat, explicit acknowledgements and current-state readback. Document isolation, stable identifiers and reconnect behavior. Example logical messages: `hello`, `state`, `permit_run`, `request_standby`, `heartbeat`, `ack`, `fault_event`, `clear_fault` (admin/physical authorization, no automatic reset on reconnect). Commands idempotent, reject stale session, no queued RUN replay; state snapshot before control resumes. Host must not directly write an EVM reset GPIO outside supervisor policy.

Telemetry per EVM: state, actual rail voltages/power-good, reset command and readback if implemented, raw FAULT/CLIP_OTW and qualified flags, heatsink temperature, optional current/power, ready, inhibit reason, fault latch/counters, event timestamps, watchdog/boot count, measurement validity. Shared source power-good and supervisor supply health; freshness and link status. Publish explicit unknown/stale rather than zero/healthy. Local hardware protection is authoritative; NXP is authoritative for requested system state and XR18 confirmed mixer gain. UI may show AMP NOT READY, STANDBY, BROWNOUT, FAULT; never show ready on stale telemetry. Normal family users may request standby/mute; clearing serious faults is admin/physical action, no arbitrary override. Keep diagnostic history bounded. Add a virtual AMP-01 device with injectable rail faults, stuck reset, missing heartbeat, stale events, startup FAULT and transport loss. Unit test host sequence, fault latch, no automatic reset and no premature unmute. Follow `aura-audio_software_spec.md` rev 0.2 or later.

## 8. Execution gates and owner inputs

| Gate | Required evidence |
|---|---|
| A0 — Inventory | Actual EVM/PSU/XR18 revisions, photos and harnesses, supply topology, mechanical constraints, baseline waveform plan |
| A1 — Characterization | Dummy-load measurements of XR18 outputs, supply decay, EVM reset/fault timing, actual transient source; quantify warning margin and root cause |
| A2 — Architecture | Compare least-complex viable solution; verified reset interface, rail thresholds, power hold-up and grounding analysis, truth table/FMEA; owner review |
| A3 — Schematic/PCB | Independent review, footprint/pinout checks, ERC/DRC clean, documented exceptions, mechanical fit and thermal review; no unresolved safety-critical issues |
| A4 — Firmware/simulation | Build reproducible; command/state/fault tests; host mock integration; watchdog and startup FAULT logic tests |
| A5 — Board-only bench | Current-limited low-voltage supply; dummy interface loads; reset default at absent power/MCU/host; threshold/timing/hysteresis/hold-up verification and power-domain fault injection |
| A6 — EVM dummy loads | Both EVMs separately and together; differential output captures at representative loads, planned transitions and controlled supply dropouts; source/mixer power losses; no real speakers |
| A7 — Integrated appliance | XR18 safe gain/OSC, NXP+AMP+AFP state consistency; verify no premature release, independent interlock, benign startup FAULT, serious fault latch, recovery; subwoofer scope recorded |
| A8 — Release | Owner-approved low-level listening only after A6/A7 pass; repeated power cycles and fault simulation, 72 h soak, report all exceptions; field rollback plan and hardware inspection |

Record each as PASS/FAIL/BLOCKED/NOT RUN, with logs and oscilloscope plots. Stage power-cycle tests (initial 10, then 100 per relevant scenario as feasible after safety approval); test each device losing power first, simultaneous and staggered restoration, short blips, repeated brownout and idle/representative load. Do not expose speakers to unverified faults. Test loss of controller power, cable unplug, MCU halt/reset, failed OSC, invalid command, lost link, cold boot, XR18 restart, deliberate standby and resumption. Verify both amps inhibit on shared upstream failure. For deliberate severe amplifier fault use safe emulated status rather than deliberately shorting speaker outputs. A successful simulation does not establish measured anti-pop performance.

Owner inputs needed: photos of actual EVMs and PSU labels, accessible connector measurements, mixer/amp power arrangement, dummy loads and appropriate scope instrumentation or qualified bench assistance. Software development can proceed using mocks without waiting for PCB. Production operation with AMP-01 enabled is gated on A6–A8; use existing setup conservatively until verified. No board-specific interface pinout or fabrication-ready schematic is claimed yet.

## 9. Primary references

- TI TPA3255 datasheet, SLASEA8A, pp. 30–31, sections 11.2–11.3: https://www.ti.com/lit/ds/symlink/tpa3255.pdf
- TI TPA3255EVM User's Guide, SLOU441, p. 5 status table; p. 19 Fig. 7 reset and monitor schematic: https://www.ti.com/lit/ug/slou441/slou441.pdf
- TI EVM board files and revision references: https://www.ti.com/tool/TPA3255EVM
- TPS3802 family datasheet: https://www.ti.com/lit/ds/symlink/tps3802.pdf (verify exact suffix and output type before interface design)

## 10. Agent handoff

Read this and the main software specification. Work on AMP-01 as a separate hardware project within aura-audio. Start with A0 and A1, build mock MCU/host protocol concurrently where feasible. Use the existing EVMs and minimum viable hardware, not a new power amp. Establish the actual cause and quantify warning/hold-up requirements before selecting parts. Do not bypass OEM protections or use Linux as the emergency path. Complete design, firmware and review artifacts with explicit physical blockers; do not manufacture, modify powered equipment or enable speakers until required gates pass. Document measured evidence and clear owner actions rather than inventing successful tests.
