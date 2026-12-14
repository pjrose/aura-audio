# AFP-01 • front panel • A REVIEW

**Fabrication hold.** This is an engineering candidate for owner review. No hardware has been built, reworked or tested here. Keep the display disconnected and JP1 open until the inspection procedure is signed. Never connect the Pico Micro-USB on this assembly.

[Verification report](docs/verification-matrix.md) · [G7/G8 procedure](docs/hardware-validation.md) · [Requirements](docs/SPEC.md) · [Decision log](docs/design-decisions.md) · [Source archive](docs/refs/README.md)

![Controls and optional second key site](artifacts/revA/renders/shaft.png)

| Review | Files |
|---|---|
|Editable electronics|[KiCad project](hardware/AFP-01.kicad_pro), [schematic](hardware/AFP-01.kicad_sch), [board](hardware/AFP-01.kicad_pcb), [pin map](docs/pin-map.md), [power](docs/power-budget.md)|
|Procurement|[BOM](hardware/bom.csv), [additional items](hardware/bom-delta.csv), [mechanical hardware](artifacts/revA/assembly/mechanical-hardware.csv)|
|Carrier and face|[Assembly STEP](mechanical/assembly.step), [editable CAD](mechanical/source/assembly.py), [dimensions](docs/mechanical-stack.md), [standard case](artifacts/revA/renders/enclosure.png), [optional Select and Kilo](artifacts/revA/renders/enclosure-select.png)|
|Board views|[Rear](artifacts/revA/renders/rear.png), [controls](artifacts/revA/renders/controls.png), [inside](artifacts/revA/renders/inside.png), [plotted layers](artifacts/revA/copper-and-plane-review/)|
|Review packages|[Fabrication](artifacts/revA/AFP-01-A-fabrication-REVIEW.zip), [assembly](artifacts/revA/AFP-01-A-assembly-REVIEW.zip), [mechanical](artifacts/revA/AFP-01-A-mechanical-REVIEW.zip), [hashes](artifacts/revA/SHA256SUMS)|
|Application|[Firmware source](firmware/src/), [UF2, ELF and map](artifacts/revA/firmware/), [protocol](docs/protocol-v1.md), [mock](tools/mock_host.py), [test logs](artifacts/revA/checks/)|
|Build instructions|[Fabrication notes](artifacts/revA/fab/README.md), [assembly order](artifacts/revA/assembly/README.md), [1:1 rear](artifacts/revA/assembly-top.pdf), [1:1 front](artifacts/revA/assembly-bottom.pdf), [circuit PDF](artifacts/revA/schematic.pdf)|

## Using the design

The panel is a removable USB input and display peripheral. Turn for relative logical gain. Tap SW1 for mute, hold 1.5 s for software standby/wake. Only the host applies changes. Normal assembly uses one key and the existing OLED. For a future channel menu the board reserves SW2 and GP13. The optional two-key bezel is a separate print. This firmware intentionally has no per-channel actions. The Pico's BOOTSEL is for service only.

Open the project with KiCad 10.0.6. KiCad F is the accessible rear, B faces the listener. Share the complete `hardware/AFP-01/hardware/` directory so library paths remain intact. Editing native KiCad files is supported. Archive any hand edits before running synthesis, which overwrites those files. Normal checks do not synthesize. Run the commands below from `hardware/AFP-01/`. The shared `.work/` directory is at the repository root. Run in a disposable working copy to preserve the checked evidence.

## Build and reproduce

This build used Windows, Python 3.12.16, CMake 4.5.1, Ninja 1.13.2, native GCC 15.2, Arm GNU 14.3.Rel1, picotool 2.3.1, Poppler 25.12.0 and the Python packages in tools/requirements.txt. Put the executable directories on PATH. SDK and TinyUSB revisions are enforced by tools/build.py. Provide PICO_SDK_PATH and, if necessary, picotool_DIR pointing at the installed picotool CMake package. Install tooling outside the source folder. Example PowerShell setup for a new checkout with Python 3.12, the compilers, picotool, KiCad CLI and Poppler installed follows.

    New-Item -ItemType Directory -Force ../../.work
    py -3.12 -m venv ../../.work/venv
    ../../.work/venv/Scripts/Activate.ps1
    python -m pip install -r tools/requirements.txt
    git clone -b 2.3.1 --depth 1 https://github.com/raspberrypi/pico-sdk.git ../../.work/pico-sdk
    git -C ../../.work/pico-sdk submodule update --init --depth 1 lib/tinyusb
    $env:PICO_SDK_PATH = (Resolve-Path ../../.work/pico-sdk).Path
    python tools/build.py

The script runs assertion-enabled C tests, Python vectors and C-to-Python integration. It builds Pico 2 ARM in two fresh directories and compares UF2 bytes, verifies target metadata and compiles a separate fixture variant. ELF debug paths and map filenames may vary. It leaves only the normal image in artifacts/revA/firmware. No USB device is accessed by these builds.

For a quick native run use the following.

    cmake -G Ninja -S firmware -B ../../.work/native -DNATIVE=ON -DCMAKE_BUILD_TYPE=Release
    cmake --build ../../.work/native
    ctest --test-dir ../../.work/native -V

For authorized G7 load tests only, after electrical qualification, create a separate build.

    cmake -G Ninja -S firmware -B ../../.work/fixture -DCMAKE_BUILD_TYPE=Release -DDISPLAY_FIXTURE=ON -DMAX_ACCEL=1 "-Dpicotool_DIR=$((Get-Command picotool).Source | Split-Path)"
    cmake --build ../../.work/fixture

The fixture restarts a five-second all-white and five-second ramp test on each display initialization. Keep it off the receiver. Restore the normal UF2 after measurement. Normal adjustable CMake parameters MAX_ACCEL and BLANK_MINUTES default to 3 and 5.

## Offline programming and bench hookup

1. Review [G7](docs/hardware-validation.md) through unpowered inspection first. No live audio system. Leave J2 empty until the relevant gate. Disconnect all power. With the rear removed hold the module BOOTSEL, connect only a protected USB data fixture to J1, release after enumeration. Check target identity with picotool and verify the UF2 against firmware/SHA256SUMS before copying to the RP2350 boot volume. Example checks are below. The bootloader resets after a successful copy.
2. Confirm CDC enumeration by serial ID. Use the mock with a verified port. No host daemon or display is needed for protocol testing. Measure current at every state. Do not connect to the FRDM before G7 passes.
3. If the image fails, disconnect, hold BOOTSEL and repeat via J1 or pulse RUN low while BOOTSEL is held. With an isolated 3.3 V-compatible debugger, use TP15 CLK, TP16 ground, TP17 data and TP3 sense only. Reset at TP14, keep debugger supply off. Never back-power via USB or SWD. Use the reviewed ELF for symbols.

    Get-FileHash artifacts/revA/firmware/afp.uf2 -Algorithm SHA256
    picotool info -a artifacts/revA/firmware/afp.uf2
    python tools/mock_host.py COM7 --script firmware/tests/faults.txt

## Regenerate engineering evidence

Use Python with assertions enabled. Require successful exit at every step. check_design.py exports from the saved project, including annotated print drawings. Its --fast option skips STEP and high-quality renders, so it cannot refresh a full package. The mechanical run uses OpenCascade, CadQuery and an off-screen VTK context. Check warnings and inspect the outputs before packaging.

    python tools/check_design.py
    python tools/review.py > artifacts/revA/checks/cam.log 2>&1
    python -u mechanical/source/assembly.py > artifacts/revA/checks/assembly.log 2>&1
    python tools/component_clearance.py > artifacts/revA/checks/clearance.log 2>&1
    python tools/package.py

Only for development from the parametric sources, run the following **before** the above export sequence. Keep tools/review.py independent of design.py when changing net assignments. Review every regenerated board. Never run synthesis over unsaved hand changes.

    g++ -std=c++17 -O3 tools/router.cpp -o ../../.work/router.exe
    python mechanical/source/models.py
    python tools/schematic.py
    python tools/board.py

The source archive is kept locally for review. Preserve publisher terms. Do not send it with production data. No automatic manufacturing, upload or firmware flashing is performed.

