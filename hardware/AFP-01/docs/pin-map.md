# AFP-01 A • electrical review

Reference frame F looks into the back of the panel, USB at left. See [sources](refs/README.md), [schematic](../artifacts/revA/schematic.pdf), [cross-check](../artifacts/revA/checks/cam.log). The drawing-based expectations in tools/review.py are maintained independently of the generator. Port labels carry connectivity on the single sheet. ERC uses directional MCU and active-device pins, with J1 A4/A1 as the sources of VBUS and ground. Unused module contacts and many connector pins are passive. The explicit cross-check, supply review and subsequent physical continuity checks are essential.

| U1 contact | Function | Other end |
|---|---|---|
|4 GP2, 5 GP3|ENC_A, ENC_B inputs|U2 6 and 4. TP10,11|
|17 GP13|SELECT_N, spare input|SW2 DNP, R15 to logic|
|19 GP14|KEY_N input|SW1, R14 to logic|
|21 GP16|OLED_DC|J2.4|
|22 GP17|OLED_CS_N, R12 high|J2.17|
|24 GP18, 25 GP19|SPI0 SCK, TX|33 ohm R10,11 to J2.7,8 and TP12,13|
|26 GP20|OLED_RST_N, R13 low|J2.16|
|27 GP21|OLED_EN, R3 low|U3.3|
|29 GP22|AUX_EN, R4 low|U4.3|
|30 RUN|reset service|TP14, pull low only|
|31 GP26|REG_EN, R5 low|U5.6|
|36|3V3_LOGIC output|J2.2, U2.5, biases. TP3|
|40|VBUS_5V input|J1, U4.1, clamps and TP1. Leave 39 VSYS open|
|3,8,13,18,23,28,33,38|GND including AGND|inner planes, TP2/6|
|D1/D2/D3 on U1|SWCLK, GND, SWDIO|TP15/16/17. Use 3.3 V reference, no supply injection|
|TP1/TP2/TP3 on U1|GND, USB_DM, USB_DP|buried lands, distinct from same-named carrier probes|
|A/B/C/D|native shell pads|GND. Leave TP4–7 isolated and unused GPIO, ADC_REF and 3V3_EN open|

GP13 and GP26 extend the original map for navigation reserve and regulator sequencing. Test-pad reference numbers are in the schematic, short net labels on the PCB. Confirm BOOTSEL access with cover removed.

## Connector and IC pin checks

- J1 A1/A12/B1/B12 plus shell to ground, A4/A9/B4/B9 to VBUS, A6/B6 to DP, A7/B7 to DM, A8/B8 unused, A5/B5 to CC1/2 each with 5.10 k to GND. GCT USB4105-GF-A 0.50 pitch central contacts, Ø0.65 locators, four plated slots 0.6 wide by 1.7 or 1.4 overall. D1 pins 1/6 pass DM and 3/4 pass DP. D2 same for CC1 and CC2. Both 2 ground, 5 VBUS. No carrier series termination. The module includes its own pair.
- U1 RP-008299 drawings rotated with native receptacle left, contact 1 at lower left. 40 sides on 2.54 pitch, row spacing 19.38. Module lands 1.60 × 3.20 with separate paste, three debug pads at right. Drawing transformed from lower edge (b) and left edge (a) into F coordinates (66.75 − b, 28.5 − a). D− and D+ centres at (16.95,17) and (16.95,19). Verify underside alignment by overlay and X-ray. Check actual revision and plating before committing to stencil.
- U3 and U4 DBV, U2 SOT457, D1/D2 SC6 all have 0.95 pitch, 1.10 × 0.60 lands, 2.60 row centres. Pin 1 upper left on F. TPS22918 IN, GND, ON, CT, QOD, OUT. C5 and C7 set ramp. U4 OUT to AUX_SW TP4. U3 OUT to TP18 then JP1 to TP7. QOD tied to respective OUT.
- U5 DSK10 pin 1 top left, 0.50 pitch, rows 2.30 apart, 0.60 × 0.25 lands. OUT to ENC_5V TP5, L2 to L1.1, PGND, L1 to L1.2, VIN to AUX_SW, EN to GP26, PS and VINA to AUX_SW, GND, FB to R6/R7. Ground EP11 measures 1.2 × 2 with 1.13 × 1.78 stencil. Inductor pads 2.4 × 1.5 on 3.7 centres. No polarity. Standard 0603, 0805, 1206 chip envelopes checked against Vishay and Murata sizes. Validate stencil volume with assembler.
- ENC1 looking from F with pins below shaft, left to right minus, A, unused, unused, plus, B. Ø0.70 finished at 1.27 pitch, y offset +6.25. U2 pins 1/3 see A/B via TP8/9 with R8/9 shunts, 2 ground, 5 logic, outputs above. B3F NO, paired 1/2 and 3/4 in opposite rows, 12.5 across, 5 between rows, Ø1.2 plus Ø1.8 locators on 9 centres. Meter before solder, reject any continuously shorted key.
- J2 SSW contact 1 on right from glass, square pad. Ø1.04 finished at 2.54 pitch. GND 1,5,6,10–14,19,20. Logic 2. Switched boost 3. DC 4. Clock/data 7/8. Reset 16. Select 17. NC 9,15,18. Grounded BS1/0 require matching 4-wire straps. The display's R14/15 are unrelated to carrier R14/15.

