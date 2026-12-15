"""Regenerate the P0 KiCad study only. Emits no pads, copper or manufacturing files."""
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5
import json

CAD = Path(__file__).resolve().parents[1] / "hardware"
CAD.mkdir(exist_ok=True)
LIB = CAD / "libraries"
LIB.mkdir(exist_ok=True)


def save(path, data):
    path.write_text(data + "\n", encoding="utf-8", newline="\n")


def uid(key):
    return uuid5(NAMESPACE_URL, "aura/amp-01/p0/" + str(key))


sheet = uid("sheet")
drawing, symbols = [], {}


def put(s):
    drawing.append(s + f"(uuid {uid(len(drawing))}))")


def font(size=1.27):
    return f"(font(size {size} {size}))"


def note(x, y, text, size=1.36):
    put(f'(text "{text}"(exclude_from_sim no)(at {x} {y} 0)(effects{font(size)}(justify left))')


def band(y, height, title, caption):
    put(f"(rectangle(start 13 {y})(end 407 {y+height})(stroke(width 0.3)(type default))(fill(type none))")
    note(17, y+5, title, 2.05)
    note(17, y+height-4.5, caption)


def wire(x, y, a, b):
    put(f"(wire(pts(xy {x:.4f} {y:.4f})(xy {a:.4f} {b:.4f}))(stroke(width 0)(type default))")


terminals = set()


def label(x, y, name, left=False):
    align = "right" if left else "left"
    put(f'(label "{name}"(at {x:.4f} {y:.4f} {180 if left else 0})(effects{font(1.2)}(justify {align} bottom))')
    ports = {"AUX_IN", "CTRL_0", "XR_GOOD", "XR_RET", "SERIAL", "NXP_RET", "U7_VDD",
             "J28_10", "J28_16", "J28_14", "LOCAL_KEY"}
    if name in terminals or not (name in ports or name.startswith(("PV_", "V12_", "PG_", "TEMP_", "MRn_", "RET_"))):
        return
    terminals.add(name)
    # Unallocated external contact. No hardware pin assignment.
    ref = f"X{len(terminals)}"
    end = x + (-12.7 if left else 12.7)
    wire(x, y, end, y)
    flags = "(exclude_from_sim yes)(in_bom no)(on_board no)"
    def hidden(r, val, a, b):
        return "".join(f'(property "{k}" "{v}"(at {a:.4f} {b:.4f} 0)(effects{font()}(hide yes)))'
                       for k, v in (("Reference", r), ("Value", val)))
    symbols["Port"] = ('(pin_numbers hide)(pin_names hide)' + flags + hidden("X", "Port", 0, 0)
                       + '(symbol "Port_0_1"(circle(center 0 0)(radius 0.68)(stroke(width 0.27)(type default))(fill(type none))))'
                       + '(symbol "Port_1_1"(pin passive line(at 0 0 0)(length 0)'
                         '(name "~"(effects(font(size 1 1))))(number "1"(effects(font(size 1 1))))))')
    drawing.append(f'(symbol(lib_id "AMP:Port")(at {end:.4f} {y:.4f} 0)(unit 1){flags}(dnp no)'
                   f'(uuid {uid(ref)}){hidden(ref,name,end,y)}(pin "1"(uuid {uid(ref+".1")}))'
                   f'(instances(project "AMP-01"(path "/{sheet}"(reference "{ref}")(unit 1)))))')


def prop(key, value, x, y):
    return f'(property "{key}" "{value}"(at {x:.4f} {y:.4f} 0)(effects{font(1.33)}))'


def block(ref, name, value, x, y, inputs, outputs, shape=None):
    """Logical pin numbers belong to the study only. External U7 retains TI numbering."""
    x, y = (round(v/1.27)*1.27 for v in (x, y))
    height = max(len(inputs), len(outputs))*2.54
    width = 13.97 if not shape else 3.81
    body = shape or (f"(rectangle(start {-width} {height})(end {width} {-height})"
                     "(stroke(width 0.28)(type default))(fill(type background)))")
    pins, applied = [], []
    for side, group in [(-1, inputs), (1, outputs)]:
        for i, item in enumerate(group):
            parts = item.rsplit(" ", 3 if item.split()[-1].isdigit() else 2)
            pin, kind, net, *number = parts
            idx = number[0] if number else str(len(pins)+1)
            dx, dy = side*(width+2.54), (len(group)-1-2*i)*2.54
            pins.append(f'(pin {kind} line(at {dx:.4f} {dy:.4f} {0 if side < 0 else 180})'
                        f'(length 2.54)(name "{pin}"(effects{font(1.15)}))'
                        f'(number "{idx}"(effects{font(0.95)})))')
            applied.append(f'(pin "{idx}"(uuid {uid(ref+"."+idx)}))')
            if net != "-":
                end = x+dx+side*2.54
                wire(x+dx, y-dy, end, y-dy)
                label(end, y-dy, net, side < 0)
    fields = lambda r, v, a, b: (prop("Reference", r, a, b-height-4.8)
                                 + prop("Value", v, a, b-height-2.25))
    flags = "(exclude_from_sim yes)(in_bom no)(on_board no)"
    definition = (f'(pin_names(offset 0.88)){flags}{fields(ref.rstrip("0123456789"),name,0,0)}'
                  f'(symbol "{name}_0_1"{body})(symbol "{name}_1_1"{"".join(pins)})')
    if name in symbols and symbols[name] != definition:
        raise ValueError(name)
    symbols[name] = definition
    drawing.append(f'(symbol(lib_id "AMP:{name}")(at {x:.4f} {y:.4f} 0)(unit 1){flags}(dnp no)'
                   f'(uuid {uid(ref)}){fields(ref,value,x,y)}{"".join(applied)}'
                   f'(instances(project "AMP-01"(path "/{sheet}"(reference "{ref}")(unit 1)))))')


note(14, 16, "AMP-01    /    Dual amplifier supervisor", 3.15)
note(218, 16, "P0    /    FUNCTIONAL STUDY ONLY     +     NO WIRING OR FABRICATION", 2)
band(22, 54, "01    /    Common control     +     Independent low-voltage supply",
     "All OK signals require positive proof. Loss of source, AUX input, stored rail or watchdog drops BOTH gates asynchronously. Stored energy supports logging only.")
block("B1", "Auxiliary", "Protected DC + hold-up", 52, 50,
      ["DC passive AUX_IN", "Return passive CTRL_0"],
      ["Pre-store output INPUT_OK", "Stored power_out V_SYS", "Rail output SYS_OK"])
block("B2", "Source", "XR18  /  isolated", 130, 50,
      ["Early passive XR_GOOD", "Return passive XR_RET", "Rail power_in V_SYS"],
      ["Valid output SRC_OK"])
block("B3", "Watchdog", "Window watchdog", 208, 50,
      ["Progress input LIVE", "Rail power_in V_SYS", "Supply input SYS_OK"],
      ["Permit output WD_OK"])
block("B4", "Control", "Supervisor MCU", 286, 50,
      ["Rail power_in V_SYS", "Host bidirectional LINK", "Source input SRC_OK",
       "Power input INPUT_OK", "Status A input STAT_A", "Status B input STAT_B"],
      ["Progress output LIVE", "Arm A output ARM_A", "Arm B output ARM_B",
       "Clear A output CLR_A", "Clear B output CLR_B"])
block("B5", "Serial", "Isolated serial", 366, 50,
      ["Data bidirectional LINK", "Rail power_in V_SYS"],
      ["NXP bidirectional SERIAL", "Return passive NXP_RET"])

for n, ch in enumerate("AB", 1):
    y = 110 + (n-1)*62
    band(y-30, 59, f"0{n+1}    /    Channel {ch}     +     Independent trip memory and hardwired permit",
         "EVM-side clamp remains attached. Release needs continuous loop current. Time startup FAULT from actual RESET rise. Latch before RESET masks the fault. Clear needs local authorization.")
    block(f"B{n}1", "Sense", "Local window monitors", 52, y,
          [f"PVDD passive PV_{ch}", f"12 V passive V12_{ch}", f"Other PG passive PG_{ch}",
           f"Sink temp passive TEMP_{ch}", f"Return passive RET_{ch}"],
          [f"Valid output OK_{ch}", f"Telemetry output ADC_{ch}"])
    block(f"B{n}2", "Boundary", "Isolation + input checks", 130, y,
          [f"Windows input OK_{ch}", f"Samples input ADC_{ch}", f"Reset input RSTn_{ch}",
           f"Fault input FLTn_{ch}", f"Clip/OTW input OTWn_{ch}", "Rail power_in V_SYS"],
          [f"Good output RAIL_{ch}", f"Reset output RS_{ch}", f"Fault output FL_{ch}",
           f"Warning output CW_{ch}", f"Samples output DATA_{ch}"])
    block(f"B{n}3", "Latch", "Hardware qualifier + latch", 208, y,
          [f"Reset input RS_{ch}", f"Fault input FL_{ch}", f"Warning input CW_{ch}",
           f"Samples input DATA_{ch}", f"Clear input CLR_{ch}", "Key passive LOCAL_KEY"],
          [f"Released input LOOP_{ch}", f"Valid input RAIL_{ch}",
           f"Healthy output SAFE_{ch}", f"Status output STAT_{ch}"])
    block(f"B{n}4", "Gate", "Trip-dominant AND", 286, y,
          ["Source input SRC_OK", "Input input INPUT_OK", "Supply input SYS_OK",
           "Watchdog input WD_OK", f"Rail input RAIL_{ch}", f"Latch input SAFE_{ch}"],
          [f"Request input ARM_{ch}", f"Permit output LOOP_{ch}"])
    block(f"B{n}5", "Head", "Isolated loop + local head", 366, y,
          [f"Excite input LOOP_{ch}", f"Return passive RET_{ch}",
           f"NC shunt open_collector MRn_{ch}"],
          [f"Readback passive RSTn_{ch}", f"Fault passive FLTn_{ch}",
           f"Clip/OTW passive OTWn_{ch}"])
    note(348, y+13, "At EVM  /  attachment TBD", 1.14)

# A separate electrical fragment. No net in this group connects to the proposed heads.
band(204, 46, "04    /    Existing EVM only     +     AAP053 A equivalent circuit for timing review",
     "R57 and C82 alone take 120 us nominal to fall from VDD to 0.3 VDD. J28 is unsuitable as a proven fast inhibit. Verify the installed boards and the MR transition limit.")
block("R57", "Resistor", "1k", 53.34, 227.33, ["~ passive -"], ["~ passive -"],
      "(rectangle(start -3.81 1.27)(end 3.81 -1.27)(stroke(width 0.28)(type default))(fill(type none)))")
wire(31.75, 227.33, 46.99, 227.33)
label(31.75, 227.33, "J28_10")
wire(59.69, 227.33, 76.2, 227.33)
label(62.23, 227.33, "RESET-SW")
block("C82", "Capacitor", "100n", 82.55, 227.33, ["~ passive -"], ["~ passive EVM_GND"],
      "".join(f"(polyline(pts(xy {s*3.81} 0)(xy {s*0.6} 0)(xy {s*0.6} 2.54)(xy {s*0.6} -2.54))"
              "(stroke(width 0.29)(type default))(fill(type none)))" for s in (-1, 1)))
block("S1", "Switch", "Reset position", 134.62, 227.33,
      ["~ passive RESET-SW 5"], ["~ passive EVM_GND 4"],
      "(polyline(pts(xy -3.81 0)(xy 3.5 2.3))(stroke(width 0.32)(type default))(fill(type none)))")
block("U7", "TPS3802", "TPS3802K33DCKR", 209, 228,
      ["VDD passive U7_VDD 4", "MRn input RESET-SW 5"],
      ["RESETn output TO_U4_18 3", "GND passive EVM_GND 1", "GND passive EVM_GND 2"])
block("U4", "PowerStage", "TPA3255  /  partial", 282, 228,
      ["RESETn input TO_U4_18 18"], ["FAULTn open_collector J28_16 19", "CLIP_OTWn open_collector J28_14 21"])
note(326, 218, "U7.3 is push-pull. Sense only.", 1.5)
note(326, 225, "U7.4 is divider-fed from +15 V.")
note(326, 231, "Check R32, R26 and PVDD coupling.")
note(326, 237, "R30 fitted, J13 open per SLAR130A.")
note(14, 257, "P0   /   SCOPE AND LIMITS", 2)
for i, line in enumerate([
    "01-03 show functions. Pin numbers are logical only. Strip 04 shows selected TI pins, with no connection to the proposed design.",
    "A and B use separate returns. No ADC input may see raw rail voltage. No speaker current, mains or AFP-01 connection.",
    "Unknown or open inputs must inhibit. Prove the EVM attachment, loss of loop, power-off leakage and manual S1 priority.",
    "References     TI SLAR129A sheets 1-3    /    SLAR130A    /    SLVS219E pp. 2-4    /    SLASEA8A pp. 20-21, 30-31."
]):
    note(14, 264 + 5.4*i, line, 1.35)


def library(prefix):
    return "\n".join(f'(symbol "{prefix}{key}" {val})' for key, val in symbols.items())


save(LIB/"AMP.kicad_sym", '(kicad_symbol_lib(version 20231120)(generator "amp")\n'+library("")+')')
save(CAD/"sym-lib-table", '(sym_lib_table\n  (version 7)\n  (lib (name "AMP") (type "KiCad") '
     '(uri "${KIPRJMOD}/libraries/AMP.kicad_sym") (options "") (descr "P0 logical functions only"))\n)')
save(CAD/"AMP-01.kicad_sch", f'(kicad_sch(version 20231120)(generator "amp")(uuid {sheet})(paper "A3")'
     '(title_block(title "AMP-01   /   Interlocks and reset study")(rev "P0   HOLD")(company "Aura Audio"))'
     f'\n(lib_symbols {library("AMP:")})\n'+"\n".join(drawing)+'\n(sheet_instances(path "/"(page "1"))))')
save(CAD/"AMP-01.kicad_pro", json.dumps(dict(meta=dict(filename="AMP-01.kicad_pro", version=1),
                                            sheets=[[str(sheet), "Root"]]), indent=2))
