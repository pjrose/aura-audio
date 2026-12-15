# Evidence plan • A0 and A1

**No powered work has been performed or authorized.** The owner has no photos available at present and reports ample space in a custom enclosure. The [review worksheet](output/pdf/AMP-01-P0.pdf) is a record for the next suitable service opportunity. Leave the present system unchanged. A0 needs no power cycle.

## A0 • Establish the installed configuration

1. Copy [inventory.csv](inventory.csv) into a local session folder under `.work/amp`. Label the EVMs A and B consistently, then identify which feeds which outputs. Record external PSU labels and the order in which the mixer, amps, host and sub normally gain and lose power. Note which event actually pops. Include control, audio, chassis, shield and power connections.
2. At a safe unpowered service opportunity, have the owner or qualified technician document both EVM assemblies, connectors, jumper positions and reset area. Disconnect all power and verify stored energy has discharged before handling. Never open a power supply or work on energized mains. Keep the XR18 closed. Preserve protective earth and OEM protections. Avoid removal of heatsinks or other irreversible changes.
3. Confirm the [TI drawing discrepancies](DESIGN.md) separately. Record connector pin-one orientation from the mating side and board side, linked and absent parts, S1 states, unpowered continuity and any parallel paths. In-circuit resistance alone may be ambiguous. Identify possible noninvasive RESET readback and a retained manual-reset interface. Do not attach a driver. If the actual circuit differs, redraw it first.
4. Map ground and clock dependencies, mounting space, keepouts, wiring lengths and service access. Verify the exact NXP UART, logic levels, isolation, supply protections and any existing early-warning output against the matching manuals. No inferred PG from a power LED. Confirm load topology and ratings before any A1 work.

## A1 • Isolate the cause before changing the EVM

Requires separate owner approval, a qualified operator, rated dummy loads in the verified configuration, suitable probes and safe bench facilities. All speakers disconnected, powered sub off and isolated. **Neither BTL terminal is ground.** Measure across the load using a differential probe rated for both common-mode and differential transients with adequate bandwidth and common-mode rejection. Keep the scope's protective earth intact and avoid hidden return paths through multiple probes or USB. Review the instrument manual and [Tektronix floating measurement guidance](https://www.tek.com/en/documents/technical-brief/floating-oscilloscope-measurements-and-operator-protection). Do not float a grounded scope. Stop if a rating, connector, load or reference is uncertain.

Start with unmodified equipment and a verified silent source. Keep gain low and bounded, preserve the production mixer configuration and start each case separately for each EVM. Later repeat together, idle and representative non-destructive loads. Use owner-operated normal controls and appropriate isolated low-voltage fixtures only. No exposed mains, forced short, induced overvoltage, protection defeat or live rewiring. Stop on clipping, unexplained heat, repeated fault, abnormal DC, or insufficient probe range.

| Case | Compare, using the same timebase | What the comparison can show |
|---|---|---|
| Cold start and normal shutdown with a stable, quiet, correctly referenced input | PVDD, +15 V, +12 V, local op-amp bias, U7 supply, actual RESET, FAULT and differential output | An output impulse here can originate at the EVM even with no mixer transition. |
| S1 reset and release while rails are stable | MR edge, U4 RESET, FAULT, CLIP_OTW and output through the full ramp | Separate U7 delay from precharge, startup pulse, actual mute completion and any reset-induced pop. Compare cold start with a reset-only start. |
| XR18 shutdown / return with EVM rails stable | Wired warning candidate, mixer analog output at actual reference, EVM input and output | Does analog instability precede a usable warning? No inference from Linux or OSC. |
| EVM supply loss with mixer stable | DC warning, PVDD at EVM, +12 V, U7 supply, analog front end, output and status | Bound earliest loss of control and source of any excursion. Compare idle with loaded decay. |
| Both supplies or shared power | Simultaneous and staggered loss and restoration, including A first and B first | Identify shared faults, ordering, cross-coupling and any remaining warning margin. |
| Later A5/A6 after review | Emulated warning, harness opens, missing supervisor supply, stuck status, watchdog, controlled LV blips and recovery | Verify a real interlock under fault. Use dummy interfaces first. Do not create a physical amplifier fault. |

Retain pretrigger and post-event data covering the whole transition. Use a fast acquisition for asynchronous events and a longer DC-coupled record for settling, precharge, supply decay and ramp. Resolve the fastest relevant edge with margin for bandwidth, sampling interval, probe skew and trigger uncertainty. For example, the roughly 70 µs illustrated startup pulse needs substantially finer timing than a millisecond poll. Preserve raw wideband records for edges and a separate consistently bandwidth-limited differential waveform for audio. Document filter delay, polarity, probe attenuation, sample rate, load, thresholds and guard. If channels are limited, repeat a condition with a common trigger and shared reference trace for diagnosis. Do not combine edges from different runs as one measured margin.

## Timing decision

Set documented limits before evaluating trials. Define unsafe as the **earliest** loss of guaranteed EVM operation, logic control, or source analog stability, whichever happens first. Define ramp completion independently using a measured settling criterion over a sustained observation interval. A zero crossing, silent input, asserted reset, or FAULT high alone cannot establish completion. Where silent output hides the ramp, use a reviewed low-level dummy-load marker or a validated independent indicator in a separate characterization run. Never claim a positive margin without observability.

- A1 feasibility uses minimum time from warning crossing to first unsafe event. Subtract the proposed 100 µs detection and 100 µs assertion budgets, measured worst reset-to-quiet interval, uncertainties and engineering guard. This screens warning candidates before selecting hardware.
- A5/A6 require both delays strictly below 100 µs, and `earliest unsafe − latest measured quiet − guard > 0` on each applicable capture. Include filter, isolation and propagation delays. Verify the logic, relevant amplifier rails and source all survive. Reject chatter under normal music peaks.
- Initial qualification is at least 500 ms with rails stable, source power proven, mixer muted with readback and analog settling confirmed. Bound RESET rise, expected FAULT pulse, precharge and ramp from measured data. After brownout require at least 1 s stable before requalification. Never issue a fresh permit from old state. Only after both READY may the host start a controlled gain ramp of at least 100 ms.
- Planned stop covers all output feeds including the sub. Ramp down and verify mixer mute within a bounded interval. If acknowledgement is missing, inhibit and record the failure anyway. Confirm actual RESET and completed shutdown before any separately approved supply action. Subwoofer hardware remains outside scope.

## Offline analysis

Use [captures.csv](captures.csv) for one record per run. Keep raw files, annotated plots and equipment photos out of Git. Use capture IDs in sanitized reports. Record missing channels as unknown. Compare with the same measurement window, load, gain, analyzer bandwidth, filter, noise floor and level criterion. Agree the transient peak, duration, DC, energy and noise/THD limits with the owner before acceptance. A quiet-looking trace alone does not prove safety.

Run from the repository root with Python 3.12. The arguments below are placeholders. No tool talks to hardware.

    python hardware/AMP-01/tools/characterize.py transient FILE.csv LOAD_OHM LEVEL_V
    python hardware/AMP-01/tools/characterize.py warning FILE.csv UNCERTAINTY_US GUARD_US WORST_RAMP_US
    python hardware/AMP-01/tools/characterize.py shutdown FILE.csv UNCERTAINTY_US GUARD_US
    python hardware/AMP-01/tools/characterize.py storage POWER_W EFFICIENCY HIGH_V LOW_V RETAINED_FRACTION SECONDS

**Transient.** CSV columns `time_us,v_diff_v`, strictly increasing time, DC-coupled differential volts after the agreed filter. Crop to the declared event window. Returns signed largest absolute sample, time-weighted mean over that window, total time outside ±LEVEL_V and integral of v²/R using linear interpolation into a resistive load. This includes any program or DC energy in the window. It does not estimate a speaker's response. Use a separate stable segment for post-event DC.

**Warning.** For a stock system use CSV columns `time_us,warning,unsafe` with both flags initially zero. Mark the first threshold crossing and the earliest unsafe event on the same capture. Supply a separately established upper bound on reset-to-quiet time, including its uncertainty. The result reserves the two 100 µs budgets and the additional guard. A positive remainder only justifies further evaluation of this candidate.

**Shutdown.** Use only when the full sequence is observable. CSV columns `time_us,warning,detect,reset_n,quiet,unsafe`. Annotate each record on one timebase. Start at `0,0,1,0,0` after the timestamp. Mark warning at the candidate physical threshold, detect at the interlock output, reset_n low at the confirmed EVM pin, quiet at independently confirmed ramp completion and unsafe at the first unsafe event.

For both timing commands each event flag persists after it changes. Keep blips and bounce in the underlying traces and reject a bouncing run. Do not invent a missing edge on a stock EVM. Edges are bracketed by adjacent samples and expanded by the per-edge uncertainty. The additional guard covers unmodeled variation. Exit 0 indicates only that this record met the timing tests, 1 indicates a missed bound and 2 indicates unusable input. A0/A1 remain physical gates.

**Storage.** For a constant-power downstream load the ideal installed capacitance lower bound is `2 P t / [efficiency × retained_fraction × (HIGH² − LOW²)]`. Enter guaranteed minimum initial voltage and worst-case converter dropout including diode, wiring and ESR loss. Include effective capacitance after tolerance, bias, aging and temperature, worst efficiency, quiescent load and leakage. Verify inrush, bleed, reverse isolation, power dissipation and actual duration under a load step. If required, prove ≥500 ms at the supervisor. That buys no additional time for the mixer or amplifier rails.

Stage the tests in [HANDOFF.md](HANDOFF.md) with evidence reviews before progressing to repetitions, controlled dropouts, integration, listening or soak. Restore stock wiring unpowered if a later trial is abandoned. Maintain the original mixer snapshot and compare the inventory before any return to service.
