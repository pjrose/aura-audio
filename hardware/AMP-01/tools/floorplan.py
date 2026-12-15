"""P0 allocation. A single source for drawing rectangles and all-layer keepouts."""
from pathlib import Path

BOARD = Path(__file__).resolve().parents[1] / "hardware/AMP-01.kicad_pcb"
out = ['''(kicad_pcb(version 20240108)(generator "amp")
(general(thickness 1.6))(paper "A4")
(title_block(title "AMP-01 / Envelope only / No fabrication")(rev "P0"))
(layers (0 "F.Cu" signal)(1 "In1.Cu" power)(2 "In2.Cu" power)(31 "B.Cu" signal)
(36 "B.SilkS" user "B.Silkscreen")(37 "F.SilkS" user "F.Silkscreen")
(38 "B.Mask" user)(39 "F.Mask" user)(40 "Dwgs.User" user "User.Drawings")
(41 "Cmts.User" user "User.Comments")(44 "Edge.Cuts" user)
(48 "B.Fab" user)(49 "F.Fab" user))
(setup(pad_to_mask_clearance 0))''']


def point(x, y):
    return f"{x+80} {y+60}"


def rectangle(x, y, w, h, layer="Dwgs.User", width=0.18):
    out.append(f'(gr_rect(start {point(x,y)})(end {point(x+w,y+h)})'
               f'(stroke(width {width})(type default))(fill none)(layer "{layer}"))')


def text(x, y, title, size=1, layer="Dwgs.User", angle=0):
    out.append(f'(gr_text "{title}"(at {point(x,y)} {angle})(layer "{layer}")'
               f'(effects(font(size {size} {size})(thickness {round(size*0.16,3)}))))')


def reserve(name, x, y, w, h):
    pts = "".join(f"(xy {point(a,b)})" for a, b in [(x,y), (x+w,y), (x+w,y+h), (x,y+h)])
    out.append(f'(zone(net 0)(net_name "")(layers "*.Cu")(name "{name} reserve")(hatch edge 0.5)'
               '(connect_pads(clearance 0))(min_thickness 0.2)(keepout(tracks not_allowed)'
               '(vias not_allowed)(pads not_allowed)(copperpour not_allowed)(footprints allowed))'
               f'(fill(thermal_gap 0.3)(thermal_bridge_width 0.3))(polygon(pts{pts})))')
    rectangle(x, y, w, h, "Cmts.User")
    text(x+w/2, y+h/2, name + "   /   KEEP CLEAR", 0.88, "Cmts.User", 90 if w < h else 0)


def allocation(x, y, w, h, title, *details):
    rectangle(x, y, w, h)
    center = y + h/2 - len(details)*1.85
    text(x+w/2, center, title, 1.08)
    for i, detail in enumerate(details, 1):
        text(x+w/2, center+i*3.7, detail, 0.88)


rectangle(0, 0, 120, 80, "Edge.Cuts", 0.08)
for x, name in [(0, "A"), (94, "B")]:
    text(x+13, 6, "EVM  " + name, 1.8)
    allocation(x+2, 11, 22, 11, "SENSE IN", "Limited at source")
    allocation(x+2, 24, 22, 18, "WINDOWS", "PVDD / 12 V", "PG / temperature")
    allocation(x+2, 44, 22, 17, "READBACK", "RESET / FAULT", "CLIP_OTW")
    allocation(x+2, 63, 22, 10, "TO HEAD " + name, "Release loop")
    text(x+13, 76, "RET_" + name + "   /   LOCAL", 0.97)

reserve("A", 26, 0, 4, 80)
reserve("B", 90, 0, 4, 80)
reserve("XR", 30, 14, 24, 4)
reserve("NXP", 66, 62, 24, 4)
# Short side legs isolate both external domains from the central return.
for x, y, name in [(54, 0, "XR"), (62, 62, "NXP")]:
    reserve(name, x, y, 4, 18)

allocation(32, 2, 20, 10, "XR18", "Wired PG")
allocation(60, 2, 28, 16, "AUX DC", "Loss before storage", "OR / hold-up")
text(60, 23, "AMP-01   /   P0", 2.3, "F.SilkS")
text(60, 27.6, "120 x 80 mm   /   SPACE STUDY ONLY", 1.12, "F.SilkS")
allocation(32, 32, 16, 26, "TRIP A", "Qualifier", "Latch", "Hard gate")
allocation(50, 32, 20, 16, "MCU", "Supervisor", "Status")
allocation(50, 50, 20, 8, "WATCHDOG")
allocation(72, 32, 16, 26, "TRIP B", "Qualifier", "Latch", "Hard gate")
allocation(32, 62, 28, 16, "SERVICE", "Local key / test", "CTRL_0 only")
allocation(68, 68, 20, 10, "NXP", "Isolated serial")
BOARD.write_text("\n".join(out) + "\n)\n", encoding="utf-8", newline="\n")
