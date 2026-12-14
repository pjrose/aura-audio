# Source trace and interface  /  P1

**X2 pins 4 and 5 were interchanged in the initial handoff notes.** The [XR18 P0AWZ_PSU drawing, p. 11](https://www.abcelectronique.com/forum/attachment.php?attachmentid=87122) shows pin 4 routing farther right to D and pin 5 dropping to C. Crossings have no junction. X3 groups 9 and 12 on D, separately from 2, 4 and 6 on C. These letters are printed in the triangular symbols. The related X18 p. 18 confirms the PSU drawing. The [pin table](pinout.csv) uses literal RET_D and RET_C. No wire order, mating face or electrical bond is physically signed off.

| Pin | X2 | X3 |
|---|---|---|
| 1 | +15 | +48 |
| 2 | +5 | C |
| 3 | +5 | +15 |
| 4 | D | C |
| 5 | C | −15 |
| 6 | −15 | C |
| 7 | +48 | +7 |
| 8 | — | +7 |
| 9 | — | D |
| 10 | — | +5 |
| 11 | — | +5 |
| 12 | — | D |

## Page 11 trace

- TR1 pin 7, the C25 negative side and IC4 return carry D. D10, L6, IC4 LM2576 and L8 produce +5. Check the HS2 connection and isolation in the assembly.
- TR1 pin 9 carries C. D2 and L5 supply +15, sensed by R34/R33, IC2 and OP1. D4 and L4 supply −15. D11 and L2 supply +7 with the same C reference and no independent regulator shown. D5, IC3 LM317HV and L3 supply +48 on C. Do not infer ratings from the rectifiers or capacitors.
- Chassis symbols at M1 and M2 differ from the C triangles at M3 and M4. C36 couples primary return to C. No explicit D–C short appears on the PSU sheet. Chassis, protective earth, converter input return and both secondary references need independent checks, including connected USB, shields, fasteners and all cable paths. No coordinate-to-M assignment or automatic PE connection in P1. X4 shows neutral and switched line, with a separate earth path. Missing center is provisional and no physical L/N order is inferred.

## Revision and harness evidence

[XR18 parts list](https://www.musictribeparts.com/pdf/behringer/XR18.pdf) p. 27 lists P0BI8 board 6 A Q05-BI806-00101 and Q09-AWZ00-00000. Page 46 references A04-AWZ00-17000 and p. 45 the P0AWZ bracket assembly. Shared parts explain the drawing name. Confirm the actual PCB suffix, revisions and regional build.

| Interface | Evidence from pp. 27 and 35 | Required disposition |
|---|---|---|
| X2 | Q81-00000-98176, 150 mm, 18 AWG, 3.96 mm, JS4008-7P / JS1121-7P. JS1120-07 is listed on main board X4. | Possible board-in at PSU. RSD describes cable transfer. Preserve the entire OEM assembly. If captive, qualify a complete duplicate loom mating at the main board, with reversible keyed carrier connector and no splice. |
| X3 | W71-23112-04751 A2006WV-12P, PSU 06. Q81-00000-04037 is a candidate 180 mm, 26 AWG, 2 mm loom at ADC X4. | Obtain exact housing, contacts and retention drawings. Check both ends, current per contact, heating with one parallel path open, latch side and engagement. |
| X4 | W71-27102-04450 JS1120-03-S1, two contacts at 3.96 mm series pitch. | OEM AC option only. Verify missing position, insulation, switch, strain relief and earth separately. |

Red pin 1 in the cable listings is a clue. Confirm visually and by continuity before assigning the board-side and mirrored mating views. Preserve all repeated pins. Never divide currents equally by assumption.

## Downstream evidence

XR18 p. 33 lists NCP1117DTARKG IC25 and NCP1117STAT3 IC28 on the ADC board. [Related X18 drawings](https://www.electronica-pt.com/media/kunena/attachments/1553/P0AWZ_service_RnDConfGLOB_Overview_P0AWZServiceManual_2015-03-25_Rev.0.pdf) p. 16 show X1.7/8 feeding +VAL and IC5 1117 with 120/357 feedback to +5VA. The drawing also joins the return pins downstream. The X18 designators differ from XR18. Confirm the actual load, dropout, sequencing and interconnection. Increasing a 7 V linear input to 9 V would add 2 W per ampere locally. Retain regulated 7 V.

XR18 pp. 29, 36, 38 and 39 list sixteen 47 µF/63 V C184–C199, 32 feed resistors of 6.8 kΩ, sixteen 390 Ω and 100 kΩ parts and sets of MBTA56/06 switches. X18 pp. 8 and 15 show switched branches with those values. This supports a stress model only. See [the review](engineering/REVIEW.md). All 16 channels remain in scope.


## Aftermarket evidence

| Visible marking | Catalog function | Interpretation limits |
|---|---|---|
| MP-LD20-23B05R2 | 5 V, 4 A AC/DC | Nameplate only |
| RAC20-15DK/277 | ±15 V, ±670 mA AC/DC | Check cross-regulation and actual loading |
| MP-LD20-23B09R2 | 9 V, 2.2 A AC/DC | Derivation of +7 V is unclear |
| JTE0624D24 | 9–36 V input, ±24 V at 125 mA, 6 W | Possible series use would provide 125 mA before derating. If fed from 9 V there is no nominal margin at minimum input. |

The visible inductors, capacitors, diodes and AC components do not establish filter values or wiring. Vendor claims about isolation do not confirm mounted topology. See [sources](references/SOURCES.md).
