# Rev A mechanical drawing notes

All dimensions in mm, nominal. Open [assembly.step](../mechanical/assembly.step) with the front toward +Z. Assembly source uses X right and Y up from lower left of carrier. Front view in the dimension table below uses y **down** from the upper left of the 180 × 64 carrier. KiCad F is the rear, mirror X only. The DXF is in the assembly frame (Y up), with separate pocket, rear-boss and PCB-only layers. No implied metal bonding or complete machining program.

| Item | Front centre x, y | Notes |
|---|---|---|
|SW1, optional SW2|15,32 and 15,49|Ø7.52 guide, Ø10.9 cap|
|OLED module|68,32.21|89.2 × 44, header pin 1 at 92.13,12.71|
|Active image|68,32|76.78 × 19.18 in 80 × 21.4 opening|
|OLED holes|26.4 or 109.6, 13.21 or 51.21|Ø2.5 module, Ø2.4 carrier|
|Encoder|148,32|Ø10 bore in Ø28 boss, Ø21.3 nut pocket|
|USB|right side, y18|16 × 10.6 aperture around z −3.3|
|Carrier mounts|5 and 175 at y5 and 59, also 103,59 and 175,31|Ø3.4 NPTH, screws from rear|
|Outside|90,32|185.5 × 69.5, wall 2.2, edge allowance 0.55, depth 30.4 excluding heads and controls|

### Section through the assembly

    +40.30  top of assumed 50 mm knob
    +29.38  Bourns shaft end       +21.44  start of flat
    +20.30  base of generic knob   +19.86  end of bushing
    +17.80  PETG front surface     +17.28  nominal installed nut top
    +15.55  inner front surface    +14.55  display envelope front
    +13.48  nut bearing surface    +13.59  header tips
    +11.05  module PCB rear        +10.33  encoder mounting face
     +8.51  SSW top                 +7.30  free switch top
      0.00  carrier B face, standoff datum
     -1.60  carrier F face          -10.0  rear cover inside
    -12.60  back surface           -14.40  rear screw heads

- Thread 3/8-32 UNEF, 9.53 available. Bearing section 3.15 + assumed lock washer 0.6 + nut 3.2 leaves 2.58 exposed. Check nut driver OD, clamping torque and PETG creep. Shoulder to PCB stack uses 10.33, terminal projection 2.88 below seating plane leaves ~1.28 after FR4. Clamp the bushing to the front bearer, fixture board loosely, then solder without preload. No lug. Check tool clearance, axial motion, rubbing and side loads before accepting.
- Original knob modeled only as Ø50 × 20 with 6.4 clearance hole and 12.5 depth, 2.5 face gap to clear threads, nominal insertion 9.08, set centre z25.3. Minimum nominal 7 to top/bottom and right carrier edges. Require actual depth, loaded mass, balance, screw torque, bearing life and radial/axial limits. Obtain Bourns guidance. Do not infer a load rating from the geometry.
- [Optional Kilo](../mechanical/kilo-envelope.step) approximates OESL-90-3-5, catalogue p9. Clear matte knurled aluminum with line, Ø23.50 grip, Ø31.75 skirt, 15.88 height. At 1.6 face gap the 17.98 × 3.99 assumed recess clears the thread end by diameter. Bore 6.35 nominal, insertion 9.98 into 12.95, about 5.99 engagement above recess. 6-32 screw axis z26.64, 2.74 from tip on the 7.94 flat. Measure recess, true fit, mass and screw point before approval. Simulated shape omits knurl, indicator and threads. Its smaller radius reduces mechanical leverage. Index line has no absolute gain meaning.
- TSW post 5.84 into 8.51 socket, header insulator 2.54. Measure actual mated stack, bottoming, LL retention, contact wipe and solder tail projection. Four Ø4.5 insulating spacers with 2.24 bores set 11.05. No tension on glass or cable. Nominal glazing clearance 1.0, horizontal and vertical reveal margins 1.61 and 1.11 per side. Check viewing angle, underside flex/components, head and nut insulation. Inspect module jumpers with display removed.
- Plunger Ø7 provides 0.26 radial clearance, retainer split ring behind guide, head bottoms on face after 0.55 travel. Tip starts at 7.40, nominal 0.10 clearance. Available 0.45 switch motion compared with 0.30 (+0.20/−0.10) travel before housing and print tolerances. **Fit hold**. Adjust tip or hard stop to actual actuation and approved overtravel. Check return and retention in all orientations. Rear stops at both keys limit bending. Second opening only in enclosure-select, use another clip and cap.
- Print a bore and boss coupon first. Model assumes six Ø4 × 5.8 M3 insert envelopes, pilot Ø4.06 × 5.9, rear M3 × 18 screws, engagement ~5.4. Select actual insert and adapt pilot/length per vendor before printing. Check that tightening cannot bottom or distort board. PETG black, front flat against bed with locally removable support under nut recess and port bridge, lid exterior down. Check shrinkage, support cleanup, walls and clip flex on MK3S. Use insulating hardware or verified clearance. If converting to metal, design isolation and a defined chassis bond with ESD review first.
- Check rear Pico USB, headers and BOOTSEL with the 8.4 nominal rear cavity. Test actual plug including overmold, withdrawal and bend radius. Example block 14 × 8 × 24 in the interference test does not establish plug engagement. Attach strain relief to chassis. Remove USB before undoing six rear screws. Remove knob and nut before withdrawing board and intact display, then undo M2 hardware and lift header evenly. No glue.

### CAD checks

The script reimports the actual KiCad STEP, flips it around Y and corrects the 0.085 model offset. It checks pairs across assembly members, including the cable block and alternate key and knob against common parts. Header pins embedded in their own insulator are excluded. The enclosure run treats the KiCad carrier as one imported subassembly. A separate tools/component_clearance.py run screens the fitted components inside it using the STEP hierarchy and position CSV. The threshold is >0.001 mm³ intersection after bounding-box filtering. This tests nominal static envelopes only. Neither run verifies tolerances, internal features of a purchased module, tool motion, pressing, friction or solder menisci. Enclosure images are CAD previews of the exterior with inactive glass, simplified port and hidden carrier omitted. Use the four KiCad renders for actual board views.

