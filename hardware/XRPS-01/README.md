# XRPS-01  /  XR18 power supply study

Aura Audio · P1 · 13 December 2026 · **NOT FOR FABRICATION OR CONNECTION**

**Keep the XR18 closed and retain a healthy original.** The leading development option uses an external 24 V source with an isolated DC carrier. It may require a reversible inlet plate, separate switching and a reviewed earth solution. No modification is authorized by this study. A true internal replacement remains under evaluation.

## Start here

- [Mounting survey](MECHANICAL.md) and [two full-scale sheets](output/pdf/XRPS-01-mounts.pdf). Original board on bracket about 150 × 80 mm, projected spans 139.5 × 70.9 mm. The RSD board appears to use different, asymmetric chassis points. The [coordinates](mechanical/photo_estimates.csv) are estimates. Keep [the physical worksheet](mechanical_measurements.csv) for verified measurements.
- [Pin trace](SCHEMATIC_NOTES.md) and [pin map](pinout.csv). The first transcription swapped X2.4 and X2.5. The XR18 PSU sheet gives D then C. No pin order is physically verified.
- [Architecture, calculations and decisions](engineering/REVIEW.md), [DigiKey candidate BOM](engineering/BOM.csv), [failure review](engineering/FMEA.md), [evidence register](references/SOURCES.md) and [validation plan](VALIDATION.md).
- [Open KiCad](hardware/XRPS-01.kicad_pro) with its local libraries. [Schematic](output/pdf/XRPS-01-schematic.pdf), [top](output/views/top.png), [bottom](output/views/bottom.png), [STEP envelope](mechanical/XRPS-01-P1-ENVELOPE.step) and [regression log](output/checks/regression.txt). All are preliminary.
- [Original handoff](HANDOFF.md) remains unchanged. G1 is blocked. Work shown for later gates is exploratory only.

## Gates and decision log

| Gate | Status | Evidence and outstanding work |
|---|---|---|
| G0 | Desk inventory complete | XR18 p. 11, parts, drawings, aftermarket and spare photo reviewed. Owner revision and actual interfaces unknown. |
| G1 | Blocked | Obtain matching assembly measurements and actual harness, ground, peak/idle, audio and temperature evidence through qualified service when available. A spare with bracket can narrow the geometry first. |
| G2 | Open | A, A120, B1, B2 and C compared. Confirm loads, charging, derating and fit. Owner decision required for a non-drop-in. |
| G3 | Study only | P1 uses independent ±15 stages, 7 V on C and a 30 W dual stage for P48 after transient review. A1, A2, A3 are unimplemented requirements. Component verification, control, filtering, supervision and independent review open. |
| G4 | Placement only | Estimated outline, silk survey marks, provisional keepouts, no mounting drills or routing. Check sign-off, cable clearance, layer count, insulation and thermal performance after G1–G3. |
| G5 | Blocked | No manufacturing data, procurement or release. Require verified BOM, assembly and safety review, final CAD and clean checks. |
| G6–G8 | Not started | Dummy loads and safety first, then mixer integration and endurance only with approvals. Retain the entire stock assembly and undo any reversible changes for rollback. |

## CAD review notes

The blue board represents an allocation study on the estimated original bracket. The two 35 µm copper layers and 1.6 mm board model are assumptions for visualization. Generic 0.25 mm spacing and 0.5 mm edge checks are CAD defaults for this study only. Determine current paths, plane separation, temperature rise, creepage and clearance independently. Keepouts on both layers reserve the center of each isolated converter, the U6 body, part of the D/C gap and approximate fastener regions. Extend barriers and prevent under-module routing outside necessary pad escape after review. Keep analog returns continuous and local. No primary region exists in P1.

THN bottom-view pins were transformed to component-side coordinates and checked against the KiCad THN30 pattern. Inputs are 1/2, positive 3, trim or common 4, negative 5 and enable 6. U6 front view runs 5 to 1 with 1.70 mm pitch. Review 0.64 mm square leads, hole plating, positional tolerance and annular rings with the fabricator before accepting any footprint. ST DPAK pad 1 is NC, pad 2 cathode tab, pad 3 anode. The polarity marking K is next to the tab. Passive lands and all models are simplified. Verify solderability, module lead trimming, retained heatsinks and body clearance with actual parts. The STEP models show the populated study only. The six hold areas have no physical pads or bodies. TP1–2 are D and 5 V, TP3–7 are C, 7, +15, −15 and +48 V. Access and guarding remain unverified.

The editable schematic uses explicit net labels and functional blocks. U1 and U2 anchor return types for ERC. A clean ERC cannot validate the contents of abstract blocks. PCB checks include schematic parity and retain all missing-pad and unrouted findings. Nothing has been waived. No independent human review has occurred.

## Rebuild and version history

P1 supersedes the 0.1 research brief. Use Git to track the full project directory, keeping owner imagery and third-party files private. The generated files are checked together with their source generators. Preserve any manual CAD edits in a separate copy before regeneration. The generator rewrites the KiCad project, libraries, pin table, estimates, budgets, BOM, reports, STEP and renders. It leaves the physical worksheet alone.

From this directory, use Python 3.12 in an isolated environment with [the listed packages](tools/requirements.txt) and KiCad CLI 10.0.6. The script looks on PATH and in the default Windows installation, or use the KICAD_CLI environment variable. Local scripts contain the original pixel picks. No reference download is needed for recalculation.

```powershell
python -m pip install -r tools/requirements.txt
python tools/rebuild.py
python tools/verify.py
```

Review output/checks/ERC.rpt, DRC.rpt, net.xml and regression.txt. The test requires the known P1 failures to remain visible. Rebaseline only after review of intended changes. The study.sha256 inventory records generated CAD, analyses and scripts for this export. KiCad and STEP timestamps and model IDs can change between runs. No fabrication exporter is included.
