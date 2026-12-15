"""Offline checks on saved files. Never regenerate CAD, connect or flash hardware."""
import argparse
import json
from pathlib import Path
import os
import subprocess
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4
import xml.etree.ElementTree as ET

AMP = Path(__file__).resolve().parents[1]
ROOT = AMP.parents[1]
CAD = AMP / "hardware"
WORK = ROOT / ".work/amp/verify"
KICAD = os.getenv("KICAD_CLI", "kicad-cli")


def run(*args, **kwargs):
    result = subprocess.run([str(a) for a in args], text=True, cwd=ROOT,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, **kwargs)
    print(result.stdout.replace(str(ROOT), ".").replace(ROOT.as_posix(), "."), end="")
    result.check_returncode()


def check_nets():
    nets = {net.attrib["name"].lstrip("/"):
            {node.attrib["ref"]+"."+node.attrib["pin"] for node in net.findall("node")}
            for net in ET.parse(WORK/"net.xml").findall("nets/net")}

    def require(net, expected):
        if nets.get(net) != set(expected):
            raise ValueError(f"Review {net}: {nets.get(net)}, expected {expected}")

    require("RESET-SW", ["C82.1", "R57.2", "S1.5", "U7.5"])
    require("TO_U4_18", ["U7.3", "U4.18"])
    for signal, pin, source, extra in [
        ("SRC_OK", 1, "B2.4", ["B4.3"]), ("INPUT_OK", 2, "B1.3", ["B4.4"]),
        ("SYS_OK", 3, "B1.5", ["B3.3"]), ("WD_OK", 4, "B3.4", [])
    ]:
        require(signal, [source, f"B14.{pin}", f"B24.{pin}", *extra])
    for i, name in enumerate("AB", 1):
        unit = f"B{i}"
        require("ARM_"+name, [f"B4.{7+i}", unit+"4.7"])
        require("RAIL_"+name, [unit+"2.7", unit+"3.8", unit+"4.5"])
        require("SAFE_"+name, [unit+"3.9", unit+"4.6"])
        require("LOOP_"+name, [unit+"4.8", unit+"3.7", unit+"5.1"])
        for net, pin, latch_pin in [("RS_", 8, 1), ("FL_", 9, 2), ("CW_", 10, 3)]:
            require(net+name, [unit+"2."+str(pin), unit+"3."+str(latch_pin)])
        for net, pin, contact in [("RET_", "5.2", "1.5"), ("MRn_", "5.3", None)]:
            nodes = {n for n in nets[net+name] if not n.startswith("X")}
            if nodes != ({unit+pin, unit+contact} if contact else {unit+pin}):
                raise ValueError(f"Unexpected domain crossing on {net+name}")
    print("PASS  shared inhibits, channel ownership, fault paths and isolated TI reference fragment")


def challenge_keepouts(layout):
    # In a disposable copy only, one unnetted track in each band on each layer.
    tests = {}
    for x, y in [(28, 38), (92, 38), (43, 16), (76, 64), (56, 7), (64, 75)]:
        for layer in ("F.Cu", "In1.Cu", "In2.Cu", "B.Cu"):
            key = str(uuid4())
            tests[key] = (f'(segment(start {80+x-0.5} {60+y})(end {80+x+0.5} {60+y})'
                          f'(width 0.2)(layer "{layer}")(net 0)(uuid {key}))')
    with TemporaryDirectory(dir=WORK) as folder:
        board = Path(folder)/"challenge.kicad_pcb"
        report = Path(folder)/"challenge.json"
        board.write_text(layout.rstrip()[:-1] + "\n".join(tests.values()) + ")", encoding="utf-8")
        check = subprocess.run([KICAD, "pcb", "drc", "--format", "json", "-o", report, board],
                               check=True, capture_output=True)
        violations = json.loads(report.read_text(encoding="utf-8"))["violations"]
        detected = {item["uuid"] for error in violations if error["type"] == "items_not_allowed"
                    for item in error["items"]}
        if detected != tests.keys():
            raise ValueError(f"Unprotected test tracks: {tests.keys()-detected}, {check.stdout}")
    print("PASS  KiCad rejected all 24 synthetic tracks across six keepouts and four copper layers")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arm", action="store_true", help="compile core for Cortex-M33, no link")
    parser.add_argument("--pdf", action="store_true", help="rebuild the review packet")
    opts = parser.parse_args()
    WORK.mkdir(parents=True, exist_ok=True)
    print("P0 offline review only. No installed hardware.")
    print("Python", sys.version.split()[0])
    run(sys.executable, AMP/"tools/test_characterize.py", "-v")
    run(sys.executable, AMP/"tools/characterize.py", "reference")
    cxx = os.getenv("CXX", "g++")
    flags = ["-std=c++17", "-Wall", "-Wextra", "-Werror", "-pedantic", "-O2"]
    binary = WORK / ("test.exe" if os.name == "nt" else "test")
    run(cxx, "-dumpfullversion")
    run(cxx, *flags, "src/amp/test.cpp", "-o", binary)
    run(binary)
    if opts.arm:
        target = "arm-none-eabi-g++"
        run(target, "-dumpfullversion")
        run(target, *flags, "-mcpu=cortex-m33", "-mthumb", "-ffreestanding", "-fno-exceptions",
            "-fno-rtti", "-I", AMP/"firmware", "-x", "c++", "-c", "-", "-o", WORK/"core.o",
            input='#include "supervisor.hpp"\nvoid sample(amp::Channel& c, amp::Time now, '
                  'amp::Timing t, amp::Shared s, amp::Inputs a) { c.tick(now,t,s,a); }\n')
        print("PASS  Cortex-M33 policy object only, no board firmware or binary")
    run(KICAD, "version")
    sch, pcb = CAD/"AMP-01.kicad_sch", CAD/"AMP-01.kicad_pcb"
    run(KICAD, "sch", "erc", "--exit-code-violations", "-o", WORK/"ERC.rpt", sch)
    run(KICAD, "sch", "export", "netlist", "--format", "kicadxml", "-o", WORK/"net.xml", sch)
    check_nets()
    run(KICAD, "pcb", "drc", "--exit-code-violations", "-o", WORK/"DRC.rpt", pcb)
    layout = pcb.read_text(encoding="utf-8")
    if layout.count('(layers "*.Cu")') != 6 or any(key in layout for key in
                                                    ("(footprint ", "(pad ", "(segment ", "(via ")):
        raise ValueError("P0 envelope changed. Review layout and update the scope of checks.")
    print("PASS  six all-layer reservations. No components, drills or routed PCB verified.")
    challenge_keepouts(layout)
    if opts.pdf:
        run(KICAD, "sch", "export", "pdf", "--exclude-pdf-property-popups", "-o", WORK/"schematic.pdf", sch)
        run(KICAD, "pcb", "export", "svg", "--mode-single", "--page-size-mode", "2",
            "--exclude-drawing-sheet", "-l", "Edge.Cuts,Dwgs.User,Cmts.User,F.Silkscreen",
            "-o", WORK/"plan.svg", pcb)
        from packet import write_packet
        write_packet(WORK, AMP/"output/pdf/AMP-01-P0.pdf")


if __name__ == "__main__":
    main()
