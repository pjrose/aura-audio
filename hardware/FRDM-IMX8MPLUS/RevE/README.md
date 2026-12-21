# Aura Audio | FRDM-IMX8MPLUS | Rev E

![Assembled enclosure (Rev D render, Rev E differs only as listed below)](../RevD/Fit.png)

## Changes from Rev D

1. **Bed-edge chamfers.** The 1.1 mm fillet on the tray bottom edge and the lid top edge is now a 1.0 mm 45° chamfer. Both edges touch the build plate. A fillet meets the plate tangentially, so its first layers overhang and tend to curl in PETG. The chamfer prints cleanly and hides elephant's foot.
2. **Wider front USB-C windows.** USB-C 1 is 13.3 mm wide (was 12.45). USB-C 2 starts 0.2 mm further left. Both receptacles sit 1.6 mm behind the front face, so the plug boot enters the window. The old window corners clipped a 12.35 × 6.5 mm boot. The web between the two windows is now 1.85 mm. See Front-Compare.png.

Everything else is unchanged: snap joint, engagement, bosses, sleeves, screw positions and vents. Rev D and Rev E trays and lids are interchangeable. Gauge, Sleeve and the test pair are regenerated from the same script.

![Front wall, Rev D vs Rev E](Front-Compare.png)

Print Tray and one lid. **Lid** includes three optional screw holes and works with zero, two or three lid screws. **Plain-Lid** has an uninterrupted top around the mounting points and uses the same snap joint. Rev D and Rev E parts are interchangeable. The Rev C latches are incompatible.

## Choose the hardware

Face the ports with Ethernet on your right. For two screws use front left and rear right. The third position is the right mounting point 25 mm back from the front edge, behind Ethernet. Rear left always takes a short board screw.

| Lid retention | M3 × 8 mm board screws | M3 × 30 mm through-screws | Printed Sleeve copies |
| --- | ---: | ---: | ---: |
| Snap alone | 4 | 0 | 0 |
| Snap plus diagonal pair | 2 | 2 | 2 |
| Snap plus all three | 1 | 3 | 3 |

Use non-countersunk pan or socket heads, with head diameter up to 5.8 mm. Screw lengths are measured under the head. Each long screw replaces a short board screw in the **same hole**. Never run a long screw through an unsupported lid. Use a sleeve at every long screw position. Keep all four PCB positions secured in service.

![Actual rim and sleeve sections with schematic screw](Sections.png)

## PETG print and fit

1. Use either the 3MF or STL files at 100%. Geometry is supplied in printing orientation. Start with a 0.4 mm nozzle, 0.20 mm layers, four perimeters, five solid layers top and bottom and 15–20% infill. No supports. Keep slicer seams off the snap ridges. The lid prints outside face down. The sleeves print vertically.
2. Optional Gauge checks the 120 × 130 mm board with the notch at the connector edge. The earlier Rev C gauge also works. Print Test-Tray and Test-Lid for a full-width trial of the two rear snaps. Face the ridges into the pockets and press at both ends. The full lid is stiffer than the sample. Check that both ends release with a fingernail or plastic pick and show no whitening or splitting.
3. Start each tray thread by hand using an M3 × 8 mm screw before installing electronics. If tight, use an M3 tap in the 2.75 mm pilot. Remove chips. With power and cables disconnected, lower the board onto the four bosses. Install the short board screws from the table.
4. For the bolted version, place one 20 mm sleeve over each remaining PCB hole. Start the long screws through the lid and guide them through the sleeves as the lid lowers. Check that each sleeve stands on the mounting pad. Seat the snaps first, then tighten just until snug. Stop if the PCB or top deflects. The long screws have 5.8 mm nominal penetration into the posts.
5. For removal, unplug cables, remove any lid screws, then lift at a side recess while supporting the tray. Work around the perimeter. Keep the loose sleeves clear of the electronics. For frequent access, use the snap alone so the board stays secured when open.

## Geometry and validation

The case envelope is 128.9 × 136.1 × 37.2 mm excluding screw heads. Four short raised beads engage the inside of the lid by a nominal 0.20 mm per side during insertion. At rest, each sits in a relieved pocket. The 0.20 mm seam is intentional. The printed fit depends on extrusion, PETG stiffness, temperature and shrinkage. Latch force and durability have not been physically tested.

The STEP-95022 B1 board top is at Z 0. The front left corner is X 0, Y 0. The hole coordinates in mm are (4.5,4.5), (115.5,25), (115.5,125.5) and (4.5,125.5). The roof is 20 mm above the PCB and the floor clears its underside by 10.4 mm. Extra heatsinks and cable boots are outside the verified model. Confirm cable seating and operating temperature on the actual hardware.

The seated CAD solids have zero overlap. Rechecked for Rev E against STEP-95022 B1: no overlap. The closest connector clearance is 0.76 mm at HDMI, then 1.15 mm at the RJ45 window. Minimum clearance from the sleeve exterior to nearby STEP components is 1.35 mm. A nominal 3 mm shank clears the PCB hole radially by 0.265 mm and the lid by 0.30 mm. Check the printed holes before assembly. The mounting pad and lid underside are intended sleeve contacts.

Assembled.step contains the tray and drilled lid in assembly coordinates. The separate STEP parts use print orientation. Run enclosure.py with CadQuery 2.8 and Python 3.12 to regenerate the geometry. Set engagement to 0.15 for a lighter hold or 0.25 for a firmer hold and reprint the test pair first. Renders and measurements are static.

![Board in tray (Rev D render)](../RevD/Tray-Fit.png)
