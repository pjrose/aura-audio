# AMP-01 • Dual amplifier supervisor

**P0 engineering study · 14 December 2026 · Fabrication and connection on hold**

[Three-page review and worksheet](output/pdf/AMP-01-P0.pdf) · [KiCad project](hardware/AMP-01.kicad_pro) · [Circuit review](DESIGN.md) · [Bench plan](BENCH.md) · [Gate status](../../docs/gate-status.md) · [Original handoff](HANDOFF.md)

Use one independent low-voltage controller near the two existing TI EVMs. Each EVM needs its own hardware inhibit that remains at the amplifier if a cable comes out. The XR18 and supply monitors must act without Linux, OSC or the USB panel. The owner reports ample space in a custom enclosure. Keep AFP-01 separate. No snap-off joint, shared supply or mains connection is planned.

**First finding.** On TI's AAP053 A drawing the obvious J28 reset route has a 1 kΩ / 100 nF filter. In an ideal discharge it takes **120.4 µs** to reach the guaranteed low input level. That alone exceeds the 100 µs assertion budget. The boards may differ, and the actual trip point is unknown. A local shunt at the manual reset switch remains a candidate with unresolved timing and retention risks. Do not wire either path from this study.

| What is here | Scope |
|---|---|
| [Functional schematic](hardware/AMP-01.kicad_sch) and [local symbols](hardware/libraries/AMP.kicad_sym) | Connected functions and a separate electrical fragment of the existing EVM. Open circles denote interface requirements. No connector pin assignments for AMP-01. |
| [PCB allocation](hardware/AMP-01.kicad_pcb) | Four layers, provisional 120 × 80 mm, six copper exclusions. Show Dwgs.User, Cmts.User, Edge.Cuts and F.Silkscreen. No footprint, hole, stack-up, isolation rating or routing approval. |
| [Inventory](inventory.csv) and [capture log](captures.csv) | Empty physical evidence fields are deliberate. Copy locally for each bench session. |
| [Analysis](tools/characterize.py) | Reference RC and divider, hold-up sizing, differential transient metrics and conservatively bracketed shutdown timing. |
| [Supervisor model](firmware/supervisor.hpp) and [host fixture](../../src/amp/README.md) | Offline only. No GPIO, serial port, production mixer, firmware image or controls for powered equipment. |
| [Check log](output/checks/verification.txt) | Saved CAD, exported net relationships, synthetic tests and freestanding C++ compilation only. |

## Reproduce

Run at repository root. Tested with Python 3.12.16, KiCad CLI 10.0.6 and GCC 15.2.0. Put `kicad-cli` and `g++` on PATH or set `KICAD_CLI` and `CXX`. Basic checks use the Python standard library. The optional flags below add the Arm GNU 14.3.1 compile check and packet generation with ReportLab 5.1.3 and PyMuPDF 2.2. All temporary results are under `.work/amp/verify`.

    python hardware/AMP-01/tools/verify.py
    python hardware/AMP-01/tools/verify.py --arm --pdf
    python hardware/AMP-01/tools/characterize.py reference

The PDF flag replaces the review packet. To regenerate the editable study from Python, run the following first **in a scratch checkout**. These commands overwrite the P0 schematic, project, symbol library and allocation. The regular checks never regenerate CAD.

    python hardware/AMP-01/tools/cad.py
    python hardware/AMP-01/tools/floorplan.py

Do not convert a clean P0 ERC or DRC result into an A3 pass. The current drawing does not select parts or prove a single installed pin, threshold, logic edge or noise limit. Keep the existing equipment unchanged until the [inspection and dummy-load gates](BENCH.md) are complete.
