# AMP-01 P0 design review

## Board decision

The enclosure is custom and the owner reports plenty of space. The electrical distances that matter are the paths between the EVMs, their supply sense points and the reset interfaces. Locate AMP-01 there. Leave room for retained cable ends, strain relief, independent access to S1 and airflow past both heatsinks. Keep the XR18 line inputs and their shields away from the EVM output inductors, power leads and digital harnesses.

| Arrangement | Decision and reason |
|---|---|
| Combined with AFP-01 | Reject. [AFP-01](https://github.com/pjrose/aura-audio/blob/aafab691fec78f1ee681e68c8d4a8089df29085c/hardware/AFP-01/docs/mechanical-stack.md) is a removable 180 × 64 mm front assembly with USB power and tight control geometry. This would carry monitoring leads to the faceplate and couple service of the panel to the interlock. |
| Snap-off from AFP-01 | No installation benefit with the space available. Independent manufacturing outlines allow different review and purchase dates. Reconsider common production panelization only with a compatible stack-up and real cost advantage. Require copper-free tabs, separate tests, separation before assembly and clearance from the display and ceramic parts. |
| One dual AMP-01 with two retained EVM interfaces | P0 choice. One source warning, one watchdog and one serial coordinator. Separate input, protection, trip memory and reset paths. A removable cable alone cannot guarantee a safe default at the far end. |
| Separate monitoring modules | Move the monitor and comparator to each EVM if cable pickup, reference offsets, shutdown delay or fault containment make central sensing unreliable. Keep one coordinator and local default inhibition. |

The [floorplan](hardware/AMP-01.kicad_pcb) budgets 26 mm along each side for a local return and 60 mm in the center for coordination, isolated I/O and reserve power. The four 4 mm-wide boundary runs and two short returns in the drawing are keepout reservations only. Determine spacing, dielectric, connectors, surge ratings and mechanical fit from the installed system. No common plane across barriers. Preserve a continuous reference plane within each domain. Crossing components still need isolated power and a defined output when either side is dead. Do not bond EVM, NXP, XR18, logic return or chassis through the board, mounting hardware, shields, programming leads or scope. Survey existing connections independently.

### Power and warning

Keep all existing certified supplies, protective earth, audio paths and speaker wiring. No mains traces, taps, AC connectors, power switching or load currents on AMP-01. A line-loss sensor alone would miss a DC supply, unplugged output or mixer fault. A documented **isolated low-voltage** early warning from an existing supply could help if it demonstrably precedes the unsafe event. Validate polarity, asserted state when disconnected, maximum delay, behavior across input dips and references. Require independent DC evidence too.

The current [XRPS-01 research](https://github.com/pjrose/aura-audio/blob/aafab691fec78f1ee681e68c8d4a8089df29085c/hardware/XRPS-01/SCHEMATIC_NOTES.md) distinguishes analog return C from digital return D and gives no verified early-warning contact. Do not depend on a replacement PSU. With the stock mixer, prefer an accessible documented warning. If absent, retain a separate qualified-service study of positive and negative analog rails, other affected rails and actual outputs. Any negative sense requires appropriately referenced translation and input protection. OSC, the +5 V domain and the phantom rail cannot establish analog readiness. No safe warning means no reset-only release.

Use independent protected low-voltage auxiliary power. Sense loss *ahead* of any ORing or stored energy and monitor the controller rail separately. Both gates must drop even if capacitors keep the MCU running. Block reverse paths to every unpowered domain. Reserve hold-up for event capture if needed. Never borrow load power from TPA3255 AVDD or DVDD, the panel or an unverified EVM pin.

## TI reference trace and discrepancies

These are **document observations**. No installed connector has been mapped. Use the [schematic SLAR129A](https://www.ti.com/lit/df/slar129a/slar129a.pdf) sheets 1–3, [BOM SLAR130A](https://www.ti.com/lit/df/slar130a/slar130a.pdf) pp. 1–3 and [layout SLAR131A](https://www.ti.com/lit/df/slar131a/slar131a.pdf) for AAP053 A. The [EVM guide SLOU441](https://www.ti.com/lit/ug/slou441/slou441.pdf) table 8 disagrees with its own figures 6–7. Confirm each assembly separately.

| Item | Standalone TI design | Inspection implication |
|---|---|---|
| J28 | 14 × 2 SSW-114-01-G-D. Guide table lists 8 × 2 SSQ-108-02-G-D. | Count contacts and establish orientation with copper evidence. Speaker outputs and analog inputs share this footprint. No generic ribbon cable. |
| R32 | 9.10 kΩ in drawing and separate BOM. Guide table lists 12 kΩ. | Changes U7 voltage and MR thresholds. Verify R26 and U7 too. |
| S1 and U7 | S1 common 5 to 4 grounds RESET-SW. This net reaches U7.5 active-low MR with C82 to ground. U7.3 drives U4.18 RESET. | Preserve S1 and U7. RESET is push-pull, high-impedance sensing only. MR needs a sink or equivalent, never an injected high level. |
| J28 signals | Drawing 10 RST-AIB through R57 to RESET-SW, 14 CLIP_OTW, 16 FAULT, 9 +12 V, 21/22 ground. R67 to PVDD unpopulated. | Treat as trace clues only. R57 is 1 kΩ in SLAR130A. No actual RESET readback at RST-AIB. |
| J13 and R30 | Optional fault feedback via R30 0 Ω and J13 unpopulated. R24/R28 are 47 kΩ pull-ups into LED monitor branches. | Verify J13 is open and both statuses are independent. A bridge can create automatic restart. Stop if fitted until reviewed. |
| Local power | PVDD feeds U1 then +15 V via J31. U2 and J32 supply +12 V, U3 and J33 supply 3.3 V. +12 V feeds GVDD via R1/R3, VDD via L7 and the op amps via L6. | Measure rail order and local op-amp behavior. R6/C83 couples PVDD changes into U7 VDD, bypassed by C84/C67. Measure U7 supply during collapse. |
| Configure and identify | J5/J6 set mode, J21 changes C_START, J16/J17 set frequency/sync. | Verify actual U4 top marking, clock coupling between boards, input links, PBTL selection and output bridges. A clock dependency may turn one local failure into a shared one. |

### Timing and logic checks

Use [TPS3802K33DCKR SLVS219E](https://www.ti.com/lit/ds/symlink/tps3802.pdf) pp. 1–5 and [TPA3255 SLASEA8A](https://www.ti.com/lit/ds/symlink/tpa3255.pdf) pp. 5–8, 17, 20–21 and 30–31. Reproduce the calculations with `characterize.py reference`. These are screening calculations with an ideal 15 V source. They exclude load, bias, temperature, transients and wiring.

| U7 divider, 3.30 kΩ lower | Open-circuit VDD | ±1% resistor extremes | Source resistance | Nominal MR low max / high min |
|---|---:|---:|---:|---:|
| 9.10 kΩ upper | 3.992 V | 3.934–4.051 V | 2.422 kΩ | 1.198 / 2.794 V |
| 12.0 kΩ upper | 3.235 V | 3.185–3.286 V | 2.588 kΩ | 0.971 / 2.265 V |

- `Vth = 15 × R26 / (R32 + R26)`. Actual VDD depends on load through `R32 || R26` plus the dynamic R6/C83 path. A 100 µA extra load could cost about 242 or 259 mV. The K33 falling threshold spans 2.87–2.99 V. At the lower 12 kΩ corner, just 195 mV separates the unloaded estimate from 2.99 V. The upper 9.10 kΩ corner exceeds the 4 V recommended supply maximum **before loading**. Neither is a measured violation. Check the actual waveform, including S1, release, standby and load dumps.
- U7 MR limits are 0.3 and 0.7 times actual VDD. For valid operation at 3.19 V or higher, an illustrative 0.20 V clamp would have at least 0.757 V low margin before ground error. Verify leakages, sink current, minimum operating voltage and off-state isolation. Do not extrapolate the 6 V MR current test or nominal 30 kΩ internal pull-up as guaranteed EVM values. A release interface must let the OEM pull-up establish high and allow manual reset even with all other power absent.
- U7 RESET to U4, conditional on U7 VDD of 3.19–4.0 V and output loading within the 500 µA test capability. VOH ≥ VDD − 0.2 gives ≥1.09 V above the 1.9 V logic threshold. VOL ≤0.2 leaves 0.6 V below 0.8 V. U4 input leakage, sense current, local return offsets and injected charge must fit that budget. Verify the real swing and 4.2 V absolute maximum on U4. A high from the divider can exceed a 3.3 V MCU pin's rating.
- With an ideal zero-ohm sink **on the header side** and MR initially at VDD, `t = −R57 C82 ln(0.3)`. Nominal 120.4 µs, 107.3–133.8 µs from ±1% R and ±10% C alone. The pull-up opposes discharge. The switching threshold can differ from VIL, and effective capacitance can vary. There is no guaranteed <100 µs path here. Do not budget the typical 15 ns MR-to-RESET figure as an upper limit.
- **Second blocker even at S1.** U7 specifies a maximum MR rise/fall transition time per volt of 100 ns/V. A nominal 100 nF on MR would require about 1 A at that slew by `I = C dV/dt`. This identifies a discrepancy with the passive release network. It is **not a drive recommendation**. Confirm actual stuffing, edge shape on both transitions and interpretation with TI. A faster sink alone cannot prove compliant release. No bypass or component changes are authorized.
- TPS3802 recovery is 240/380/560 ms min/typ/max under the stated 25 °C switching conditions, not a universal timeout. The minimum alone is short of the 250 ms TI recommendation after PVDD. Qualify power for ≥500 ms independently before permitting MR release. Start the next timer at **observed U4 RESET rise**. Figure 32 illustrates about 70 µs of FAULT low, then precharge on the order of 200 ms and a further output ramp. Neither illustration is an acceptance window.
- Distinguish the separate power-on short check in BTL/PBTL (section 9.4.1.4 in the datasheet). FAULT can be low and RESET changes ignored during that check. Capture it on cold boot. RESET otherwise masks fault indication, so a high FAULT during reset never clears a recorded fault. Capture the original event before reset. Re-release following a fault requires at least 4 ms from FAULT falling (section 9.4.1.8), inspection and full requalification. Retain CLIP_OTW as one combined active-low indication and require it clear at release.

## Interlock contract and failure review

For channel i, continuous release requires `INPUT_OK AND SYS_OK AND WD_OK AND SRC_OK AND RAIL_i AND SAFE_i AND ARM_i`. These are logical conditions. MCU arm is only one input. Implement trip-dominant hardware with startup defaults off, asynchronous drop and stored trip or rearm lockout across a short glitch. A high level left by a stuck MCU must never rearm a tripped gate. Watchdog servicing must require progress through the whole control cycle. Provide an independent, bounded hardware startup qualifier keyed to actual RESET readback. Never mask rail, thermal, manual or watchdog inhibition. Local safety remains required if the UART, NXP, USB or MCU stops.

| Condition | Loop A | Loop B | Required result and proof |
|---|---|---|---|
| Unpowered, boot, local standby, missing permit or watchdog | Off | Off | Each EVM-side shunt defaults closed. Verify all orders, including the supervisor dead first. |
| Shared source or power bad, unknown or disconnected | Off | Off | Drop before storage runs out. Force fresh authorization after ≥1 s stable plus normal qualification. |
| A rail, readback, thermal input or harness invalid | Off | Independent | Prove with B powered. Repeat mirrored. Host withholds system unmute until both ready. Treat shared clock or supply loss as shared. |
| A qualified fault including second pulse or startup timeout | Off, latched | Independent | Retain cause as RESET masks status. Inspect, require local clear and healthy inputs. Power or link cycling cannot clear. |
| Both qualified, XR18 confirmed muted and fresh permit | On | On | S1 still wins. Verify actual RESET edges, bounded FAULT clear, settling and ramp. Keep mixer muted until both READY. |
| Host lost | Off after lease | Off after lease | Hardware trips always win immediately. Reconnect reads state, never resumes queued RUN. |

**Disconnected head is a design stop.** A central open-drain output, or a normally closed contact mounted only on AMP-01, leaves the stock EVM free to run when the cable is pulled. Study a de-energize-to-inhibit solid-state contact or normally conducting device at each S1, with isolated release energy over the cable. Evaluate off leakage, release delay, control discharge, local ground loss, cable short, stuck-open and stuck-on behavior using dummy interfaces. A conventional relay or slow optical switch gets no timing credit without maximum specifications. A shunt removed *from the EVM* cannot inhibit that EVM. Require a captive attachment with a proven disconnect strategy or an independent default-off supply permit covering removal. Verify every separable junction and individual conductor. If neither is feasible, stop and review another architecture with the owner.

Use source-limited Kelvin sense pairs, independently protected at the origin and at entry. Design default-invalid bias, hysteresis and open-wire detection. Loss of an open-drain FAULT conductor can resemble healthy high. Prove continuity or active end-of-line supervision separately. No unprotected PVDD in a remote loom. Size voltage dividers only after A1. Bound normal and transient voltage, resistor working voltage and dissipation, split-string faults, clamp currents with the receiver off, comparator common-mode and leakage. Budget gain error, reference, offset, hysteresis, temperature, noise, filtering and propagation at the slowest crossing. For each falling threshold require the highest actual trip below normal load valleys with noise allowance and the lowest actual trip still early enough in the fastest collapse. If no interval exists, change the warning source or protection strategy. No generic PVDD threshold, assumed grounding, added input switch, current shunt or speaker relay.

A0–A2 remain open. No reset-only solution can be endorsed without margin measured against **both** the onset of XR18 instability and loss of EVM control. Evaluate a separately rated differential mute or two-pole output disconnect only if the measurements justify it.
