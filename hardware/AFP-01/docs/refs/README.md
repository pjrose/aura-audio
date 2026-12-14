# G0 · Source register

These are local research copies for the owner's design review. Copyright and reuse terms remain with each publisher. Do not publish the archive or send it to a fab. See sources.csv for exact retrieval URLs and SHA-256. Files are the versions retrieved 2026-12-13, not representations of purchased revisions. HTML captures may reference online resources.

| Reference | Drawing evidence used |
|---|---|
| S1 | Bourns EM14 rev 11/22 pp 1–5. A0D C24 L064N, no optional brackets. Axial pins below the axis. Looking into the rear of the part from the electronics side, minus, A, SW, SW, plus, B. Switch positions isolated. Ø0.457 ±0.026 pins, drawing Ø0.64 PCB, allow Ø0.70 finished, 1.27 pitch. 8.00 − 1.75 = 6.25 from shaft. |
| S2, S9 | Newhaven rev 7, 25 Aug 2024 pp 3–9 plus manufacturer's redesign notice (JSON) and Solomon SSD1322 §8 power diagrams. Pin 1 on right as viewed from glass. SPI and option 1 only. |
| S3, S8 | [Official portal](https://pip.raspberrypi.com/categories/1005-raspberry-pi-pico-2) RP-008299-DS-3 figs 3–6,11, RP-009061-CA-2 STEP (MIT), pinout, Fritzing, RP2350 appendix D, SDK and TinyUSB. No Pico 2 production KiCad source there, see datasheet release history. Fig 4 enlarged independently of net list shows TP3 on left, TP2 right from component side with USB at top. Appendix B independently shows USB pins 3/2, R12/R13 27 ohm, D1 and 4u7 on VSYS. |
| S4 | [Nexperia original rev 12](https://assets.nexperia.com/documents/data-sheet/74LVC2G17.pdf) §§7, 13 and SOT457 drawing reviewed online. Direct download denied. Local manufacturer rev 12 via LCSC, two earlier comparison copies also archived. GV pin 1/2/3/4/5/6 = 1A/GND/2A/2Y/VCC/1Y, 0.95 pitch. |
| S5 | TI SLVSD76C DBV §pin functions and table 2. U3/U4 1–6 IN, GND, ON, CT, QOD, OUT. SLVS696D DSK0010A example layout and §§6–11. U5 OUT, L2, PGND, L1, IN, EN, PS, VINA, GND, FB, EP=PGND. Bourns SRP4020TA recommended pads. SRN3015TA rejected (NRND). |
| S6 | Omron B3F p753 top view, also [Omron drawing](https://components.omron.com/amusement/products/pdf/b3f.pdf). SSW-S rev A Ø1.04, SSW/TSW series and [exact post](https://www.samtec.com/products/tsw-120-07-g-s). Kilo catalogue p9 candidate. |
| S7 | NXP product capture and block PDF. The original [X AIR OSC reference](https://mediadl.musictribe.com/download/software/behringer/XAIR/X%20AIR%20Remote%20Control%20Protocol.pdf) could not be retrieved from Music Tribe. XAIR.pdf and XAIR-2015.pdf are public mirrors (firmware 1.11 or higher and version 1.11 dated 24 August 2015). XR18-block.pdf is supplementary. Original mirror bytes preserved despite Poppler graphics syntax warnings in that block diagram. All three Git blob IDs matched. Host context only. No mixer controls in this project. |
| S10 | USB 2.0 collection incl suspend ECN, USB Type-C release 2.5. GCT drawing USB4105 B4 sheet 1, ST DS4260 rev 7 Fig 1 USBLC6-2SC6. JLC stackup capture, 4-layer 1.6. |

S5 passives include the Vishay D/CRCW and TNPW sheets, Murata GRM catalogue and individual reference sheets for all four capacitances. Confirm bias, termination, tape suffix and life-cycle status at purchase. The reference sheets include mirrored copies, which may predate the latest corporate catalogue. Use the current approval sheet at procurement.

## Inventory hold

Assume one each per original §2. There are no photos, receipts, caliper data or incoming labels here. Require traceable records at G7 before population, including the actual OLED option, the bare SC1631 and shaft hardware. No substitutions authorized. The orderable strings in the BOM are engineering selections. Recheck packaging, stock and manufacturer status before procurement.

## Public checkout

This branch includes the reference register and SHA-256 digests. The source copies remain in the local archive. For the full archival check in tools/package.py, restore the files named in sources.csv to this directory from authorized sources first. The board and firmware checks run independently of that archive. The public copies of the original build and packaging logs redact the local Windows profile name.
