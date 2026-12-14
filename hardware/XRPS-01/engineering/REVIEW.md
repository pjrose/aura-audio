# Power and reliability review  /  P1

**No release decision.** Keep a healthy original in service. The external DC architecture is the preferred experiment because it moves AC conversion and some heat outside. Owner approval of a reversible panel, switching and earth solution is still required. The P1 circuit is a low-voltage feasibility study. All five rails and both harnesses are required. No software interlock, 9 V substitution, omitted phantom rail or discrete primary.

## Architecture comparison

Each branch below ends in hardware supervision and disconnection before the harness. These functions remain open requirements. D and C denote the literal OEM returns. BUS_RTN is a third node. U3 and U4 are independent isolated sources sharing only their intended C midpoint. U5's midpoint stays internal.

```
A    GST90A24-P1M outside -> removable DC inlet -> protection -> 24 V bus
B1   stock switched AC + separate PE -> approved front end under review
     IRM-90-24 -> protected 24 V bus
B2   stock switched AC + separate PE -> IRM-30-5 -> 5 / D (omit U1)
                                    -> IRM-60-24 -> protected 24 V bus
     A, B1 bus -> U1 -> +5 / D -> X2 and X3
     all buses -> U2 -> 12 / C -> U6 -> +7 / C -> X3
               -> U3 -> +15 / C -> both
               -> U4 -> -15 / C -> both
               -> U5 -> +24 and -24 end-to-end -> +48 / C -> both
C    stock isolated supply -> IC4 -> +5 / D
                           -> TR1 secondary -> +7 and +/-15 / C
                                           -> IC3 -> +48 / C
```

| Option | Source and packaging in mm | Screen at 61.78 W out, low DC tolerance | Priced subtotal USD | Assessment |
|---|---|---|---:|---|
| A | 24 V 3.75 A, external 145 × 60 × 32 | 3.07 A, 0.68 A spare, 9.65 W inside, 7.94 W outside | 508.56 | First DC study. Source fails a severe switching demand. |
| A120 | GST120A24-P1M, 24 V 5 A, 167 × 67 × 35 | 3.07 A, 1.93 A spare, 9.65 W inside, 8.38 W outside | 522.46 | Larger reserve, different earth path and higher fault energy. Separate qualification. |
| B1 | IRM-90-24, 87 × 52 × 29.5 | 3.02 A, 0.73 A spare, 14.51 W inside | 490.57 | One mains block. Tight fit, more heat and barrier work. |
| B2 | IRM-30-5, 69.5 × 39 × 24 and IRM-60-24, 87 × 52 × 29.5 | 2.07 A on 24 V, 0.43 A spare. 4.00 of 6 A on 5 V. 16.19 W inside | 414.11 | Separate starts, two inrush paths, hottest, no established fit. |
| C | Original bracket and PSU | All rail headroom, actual losses and temperatures unknown | 0 to retain | Preserves switch, shielding, chassis, harnesses and baseline. Service by condition. |

[DigiKey US BOM](BOM.csv) uses indexed quantity-one prices and selected observed counts from different crawl dates, reviewed 2026-12-13. Some indexed prices and quantities disagree, including the adapters. Counts are screening evidence only. Lead weeks are standard manufacturer lead times, not promised delivery. Only priced rows with the option token count. A120 swaps the adapter in A. ALT rows otherwise excluded. No freight, taxes, PCB, service, tooling, control circuitry beyond the A1 candidate, full protection, filters, panel, loom, insulation or mechanical hardware in totals. B pricing omits the AC integration parts. No purchase list is complete. Check active status, stock, price, lot traceability, current certificates and PCN/EOL notices at freeze. Prefer stocked one-source parts, keep alternate designs qualified separately. The common THN footprint reduces redesign work but concentrates supply risk. Stock dips on THN 15-2413N and THN 30-2413 favor the stocked WI pair.

For context [Klinkers](https://www.klinkerselectronics.be/shop/cp10-00346-000-behringer-xr18-psu-2080) lists the service spare at €88.51 and [RSD](https://www.rsdsound.co.uk/product/behringer-xr18-power-supply-pcb-upgrade-replacement/) lists £235. Neither is part of the proposed DigiKey order. Verify revision, contents, availability and service costs. Recap cost and life require inspection of actual parts. Avoid replacing a healthy OEM supply solely on age.

## Sources, grounding and fit

- A has 90–264 Vac input at the external Class I brick, 24 V ±3%, 200 mVpp maximum, 1 s setup, 50 ms rise, 20 ms typical hold. Check loss of rated output below 100 Vac or above 40 °C. Hiccup overload, repower after OVP or thermal shutdown. The P1M lead is nominal center positive 5.5/2.5 × 11, 1.2 m 16 AWG. The manufacturer's GST90A diagram shows negative separate from FG. Verify the actual unit. Budget at the plug, then allow 100 mΩ loop for the jack, wiring, protection and copper. At 3.07 A that is 0.31 V and 0.94 W. Confirm hot contact resistance, plug length, panel insulation, contact rating, touch safety, polarity, strain relief and retention. A nonlocking barrel needs verified restraint. No connection to stock AC contacts.
- A120 has 85–264 Vac input, 24 V ±3%, 180 mVpp, 2.5 s setup at 115 V, 30 ms rise, 20 ms typical hold. P1M negative is connected to AC FG on this model. Do not use the DC return as a protective conductor. Review induced loops and qualified protective bonding for either variant. A removable, keyed inlet plate and DC-rated control could avoid new holes. No stock switch reuse or changes to PE without verification.
- B1 has 24 V ±2%, 200 mVpp, 1 s setup, 30 ms rise and typical 10/30 ms hold at 115/230 Vac. B2 has outputs ±2.5%, 120/150 mVpp on 5/24 V, 1.5/2 s setup at 115 Vac, 30 ms rise, 12 ms typical hold at 115 Vac. All use hiccup overload recovery. B1 OVP requires repowering. B2 sheets describe output shutoff with Zener clamping. One side could remain live. The 24 V overvoltage limit can reach 32.4 V and the B2 5 V limit 6.75 V. Verify exact line and thermal curves. A rotated IRM-30 can sit beside IRM-60 but the remaining strips, connector zones, four THNs, cooling and insulation need a new fit study. The long 87 mm module cannot rotate across 80 mm. No mains layout attempted.
- RSD's compact four modules suggest separate 5, bipolar and 9 V AC/DC sources plus a possible 48 V stage. Its 6 W module cannot cover 7.68 W. The 9 V rail's destination, exact filtering and all-channel performance remain unknown. The required X2 cable cut conflicts with reversibility.

## DC design and component limits

Data sources and page references are in [the register](../references/SOURCES.md). All THNs are 25.4 square × 9.9 nominal, functional insulation, 1.6 kVDC test, maximum case 105 °C, open enable on, no minimum load, automatic short recovery and 30 ms maximum startup. Never rely on short recovery for sequencing. The 18–36 V pair can stop near 17.5 V while WI units run down to 9 V. Demand a common bus cutoff with hysteresis before that split. None supplies a guaranteed system hold-up time.

| Ref | Conversion, rating and typical efficiency | Screen load / spare, A | Loss W | Output checks |
|---|---|---:|---:|---|
| U1 | THN 30-2411, 5 V 6 A, 90% | 4.001 / 1.999 | 2.22 | C1 22 µF, 7200 µF ceiling |
| U2 | THN 30-2412, 12 V 2.5 A, 91% | 1.297 / 1.203 | 1.54 | C2–3 44 µF total, 1200 µF ceiling |
| U3, U4 each | THN 30-2413WI, 15 V 2 A, 89% | 0.673 / 1.327 | 1.25 | Two 22 µF each, 1000 µF ceiling |
| U5 | THN 30-2425WI, ±24 V 625 mA per side, 91% | 0.161 / 0.464 | 0.76 | 4.7 µF on each half, 180 µF ceiling per half |
| U6 | TSR 3-24150, adjustable to 7 V 3 A, 90% assumed | 2.001 / 0.999 | 1.56 | 500 µF max, ESR above 1 mΩ. No extra output capacitor selected. |

- THN single outputs specify ±1% setting, 0.2% each line and load regulation. Dual line/load terms are 0.5/1% with 5% cross-regulation at 25/100% imbalance. A single THN 30-2423 for both analog rails would save one module and about $81 before passive changes. Cross-regulation alone could consume the entire provisional ±5% target. Keep independent regulators until actual asymmetry, fault behavior and beat noise are known. U4 positive goes to C. D1 and D2 oppose reverse voltage, D3 and D4 protect individual U5 halves. Check shorted and open diode faults, leakage, pulse ratings and copper temperature.
- THN ripple figures around 75 mVpp typical per listed output at 20 MHz use the indicated X7R test capacitances. Ripple on the outer U5 terminals can add. A 25% step has typical 250 µs response. Current limits of 140% typical for U1/2, 150–205% for WI, and OVP at 112–164% cannot protect the mixer by themselves. Never tie MID24 to C, D or chassis. Series behavior needs supplier confirmation and testing.
- U6 runs from isolated 12 V within 10–30 V with at least 3 V headroom. Published 95% refers to 12 V output. The archived trim relation R in kΩ = 8.4/(V−5) gives 6.991 V with 4.22 kΩ to C. Verify with current documentation. Set, line and load terms alone reach 2 + 0.2 + 0.8% before harness drop, trim and temperature. Ripple typical 150 mVpp, startup overshoot up to 1%, 50% step up to 500 mV and 220 µs. No minimum load, typical current limit 220%, auto recovery. Confirm ramp, thermal curve, output impedance and full downstream capacitance.
- The preliminary MLCCs reproduce nominal ripple test conditions only. Check DC bias, tolerance, aging, flex cracking, microphonics, ripple, ESR and cable resonance. No arbitrary LC values. The archived U6 input filter example would put 370 µF plus 44 µF on U2. Check present application notes, damping, reflected ripple, source impedance versus converter input impedance, saturation and startup before adopting any network. Obtain conducted and radiated EMI filters for the actual models. Do not assume Class B. Minimize loop areas, keep D current out of C, maintain each return plane and measure common-mode currents. Five isolation capacitances up to 1.5 nF each still couple switching noise. U1 near 275 kHz, U2–5 near 330 kHz and U6 at 270–330 kHz can produce audible difference products.

## Budget and life

[Sources](sources.csv), [stages](stages.csv) and [case estimates](thermal.csv) are generated by [budget.py](../tools/budget.py). The documented 30 W input rating provides context only. The hypothetical mid case gives about 30 W at the wall and 3.52 W inside A. The 61.78 W stress sums 4, 2, 0.67, 0.67 and 0.16 A at 5, 7, +15, −15 and 48 V. No scenario is an observed idle, peak or current allocation. A constant-power load solves I(Vmin − IR) = P, with R = 0.1 Ω for A or 0.05 Ω for B. Include bleeds and count U6 once. Exclude downstream wiring, guards, input filter losses beyond R, dynamic response and quiescent variation. B2 replaces U1 and C1 with its own 5 V source. Its 5 V path loss is optimistic. Efficiency points describe nominal full load, and the five-point reduction is sensitivity only.

At 50 °C local air, 15 K/W typical case-to-ambient puts U1 near 83 °C, or 103 °C with five efficiency points lost. At 60 °C the latter exceeds 105 °C. THN-HS1 at 13.8 K/W typical would still give about 99 °C at 50 °C. Target at least 15 °C case margin for this study. At 50 °C and 85% that limits U1 to roughly 3.0 A without a sink. Prioritize lower loss or a validated heat path if measured demand exceeds this. Never use a case contact to short an isolation boundary. Check mutual heating, extreme air temperatures, orientation, blocked vents, local hotspots and U6 separately. No assumed enclosure airflow or guaranteed derating margin.

For added wet capacitors require ripple-adjusted vendor data, 105/125 °C rating, measured core estimate and adequate voltage margin. If a manufacturer permits a 10 °C doubling model, 5,000 h at 105 °C gives 40,000 h at 75 °C or 80,000 h at 65 °C before correction and caps on extrapolation. This illustrative calculation does not apply to the MLCCs. Sealed module and adapter internals need supplier life curves. System life is undetermined.

## Phantom and protection decisions

[Direct capacitance](phantom.csv) assumes two equal 4.7 µF parts. Each half sees 4.7 + 2C µF for direct external C. At 47 µF and 30 ms the screen draws 240 mA, but at 5 ms it exceeds 625 mA. At 100 µF the capacitance alone exceeds the limit. The 47 kΩ bleeds dissipate about 12 mW each and take roughly 10.5 s to reach 5 V with that 47 µF still connected. They cannot discharge an isolated load after A3 opens. Verify both sides including return current through downstream switches. R2–5 bleed raw rails, up to 48 mW each at nominal.

[Switched channels](switching.csv) instead model each switched 390 Ω / 47 µF branch supported by the related schematic. Do not sum these as directly paralleled capacitors. Approximate 1 mA switch drive per enabled channel, 100 kΩ bleed and 10 mA constant load per input with a stiff rail. Sixteen loaded channels request about 184 mA steady. At 10 ms spacing the last step requests 451 mA nominal or 496 mA with 56.4 µF and 370.5 Ω assumed. Simultaneous demand approaches 2 A. These figures omit source sag, transistor limits, switch timing and microphone dynamics. No behavior of mixer firmware is assumed.

This disqualifies a 125 mA solution for the screen and leaves little one-channel startup margin on the earlier 315 mA THN 15N. P1 uses the 625 mA WI device with lower specified ripple and more capacitance margin. Even it cannot maintain a stiff rail for the simultaneous case. With the other rails also stressed, the 496 mA case calls for 3.85 A at the 90 W adapter or 4.13 A under reduced efficiency. A120 covers that current only. Test controlled current-limited charging, a separately protected energy buffer if necessary, and actual recall transitions. Do not depend on user staggering. Verify the supply at all XLRs against applicable P48 limits and OEM performance.

- A1 must block reverse connection, hot plug and reverse energy, handle inrush within MOSFET safe operating area and shut down consistently. The LTC4368-2 uses external back-to-back FETs. At normal output its 40–60 mV forward threshold spread plus a 1% shunt cannot guarantee both 3.31 A delivery and a 3.75 A ceiling. See [entry.csv](entry.csv). Use it only for coordinated fault interruption or seek tighter limiting. Budget divider tolerances at 492.5–507.5 mV and hysteresis. Prove cable and fuse coordination with the actual source, including hiccup. Manufacturer slow input fuse suggestions of 3 A per THN 30, 6 A per WI and 5 A for U6 do not guarantee clearing with this adapter.
- A2 needs a low-drop 5 V path. At 4 A, allowing 3% minus 1.4% static module error leaves only 20 mΩ for all losses before thermal or transient terms. TPS259824L offers low resistance but its 16.9 V OVLO is unsuitable alone. A3's 7 V TPS259474L candidate could drop 90 mV at 2 A using 45 mΩ. Prove the voltage window first. Use appropriately rated bipolar and phantom protection. A 60 V part by itself cannot cover a theoretical 1.64 × 48 V fault.
- Require hardware default-off guards, independent over/undervoltage detection, isolation-preserving common shutdown, backfeed blocking, thermal trip, supervised reset and discharge. Test bipolar tracking and +48 last on, first off against the OEM. Module enables are open in P1. No fault bus or actual cutout is implemented. A1–A3 are area reservations only.

[Safety and verification actions](FMEA.md) remain mandatory. No compliance, life, noise, mounting, charging or readiness claim follows from this study.
