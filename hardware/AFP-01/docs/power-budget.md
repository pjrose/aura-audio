# Design envelope · no measurements yet

Host 5 V through data cable to J1, contacts and D1/D2 clamps directly to U1. One protected USB source only. Check host and fixture fault limits, cable drop and shorts before target connection. USB 2 §7.2 and suspend-current ECN govern. No claim of certification.

| Load | Nominal VBUS mA | Assumption |
|---|---:|---|
| U1 |65|engineering allocation including conversion, compare RP example peak boot 71.3 mW, no maximum guarantee|
| EM14 |32.5|26 mA max at 5 V, assume 80% converter efficiency|
| OLED logic |0.2|200 uA at 3.3 V, conservative input estimate|
| OLED converter |170|published max at 5 V all white|
| Other loads |25|bias, switching and additional margin, estimate|
| Total |292.7|300 goal. At 4.40 V scaled constant power ≈333 mA. Measure actual I/V curve|

Use provisional 400 mA configuration. Replace with measured worst case rounded up in 2 mA units with margin, never exceed 500 or port limit. Off branches before configuration leave ≈90.2 mA allowance against 100. Suspend both gates off, logic alive, measure **≤2.5 mA** within USB limits. Running Pico clocks make excess plausible. Use only on a bench until verified, evaluate low-power clock gating/USB wake if exceeded. A host no-autosuspend setting cannot demonstrate compliance.

Pico VSYS C1 4.7 uF downstream of D1 conservatively counted with 2.2 uF U4 local = 6.9 nominal, 8.28 at +20%, plus parasitics. Converted secondary charge is not included. Test equivalent attach inrush against 10 uF / 44 ohm fixture limit, scope 3V3 and VBUS. U4 also isolates U3 input and U5 input from initial attach. TPS22918 CT 2.2 nF gives typical 5.435 ms at 5 V (TI table 2). Estimate 10–90% I = C × 4 / 0.005435, ~9 mA for 12.3 uF, ~17 mA for assumed 22 uF OLED side. Unknown module capacitance, boost startup current and converter output charge require traces. QOD to switched output, no external injection. Scope off discharge and restart. U3 QOD acts on the module converter input only. Keep its internal VCC and VDD pins untouched. On controlled shutdown send AE, remove boost, keep logic alive. Abrupt USB loss may leave internal VCC up longer than VCI. Capture both against SSD1322 figure 8-15 and confirm with Newhaven before release. Add sequencing or hold-up if needed. Qualify effective ceramics at DC bias and temperature, increase case if U5 input <4.7 uF or total output <10 uF. Verify switch CIN ≥1 uF effective.

U5 PS high and separate enable after U4 settles. Feedback 180k/20k 0.1%, 25 uA, 500 mV. With 495–505 mV and opposed resistor tolerances ≈4.941–5.059 V before line/load, add ±1% for published line/load terms, leaving ~140 mV transient and drift margin each way. Shielded 1.5 uH ±20%, SRP4020TA Isat 7 A vs 1.3 A max average switch limit. Scope both operating modes crossing 5 V. No bypass. Validate 4.75–5.25 at encoder pins, 4.4–5.25 V fixture, starts, steps and reversals.

U2 Ioff and 5.5 V tolerant inputs. 100k shunts define off inputs and load the 10k pull-ups lightly. Source high 4.0 V minimum, estimated loaded ≥3.63 vs VT+ max 2.2 at 3 V and 3.1 at 4.5 V up to 85 C. Low spec 800 mV at **25 mA** does not guarantee crossing minimum VT− 600 mV at 3 V. Actual load is much lower. Require scope margin over temperature (target VOL ≤0.4 V) or qualify comparator interface. Do not infer pass from typical behavior.
