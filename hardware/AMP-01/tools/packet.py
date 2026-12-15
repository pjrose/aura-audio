"""Create the A3 P0 review and field worksheet from the verified CAD exports."""
from io import BytesIO
import pymupdf
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A3, landscape
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit

from characterize import reference

W, H = landscape(A3)
ink, blue, accent = "#143344", "#205D78", "#007560"
rust, soft, rule = "#A33B19", "#F0F6F6", "#AFC3C7"


def write_packet(work, output):
    buf = BytesIO()
    c = Canvas(buf, pagesize=(W, H), invariant=True)
    c.setTitle("AMP-01 P0 | Engineering review")
    def line(x, y, end, color=rule, width=1):
        c.setStrokeColor(HexColor(color))
        c.setLineWidth(width)
        c.line(x, H-y, end, H-y)

    def fill(x, y, w, h, color=soft):
        c.setFillColor(HexColor(color))
        c.rect(x, H-y-h, w, h, stroke=0, fill=1)

    def text(x, y, txt, size=14, color=ink, bold=False):
        face = "Helvetica-Bold" if bold else "Helvetica"
        if x + c.stringWidth(txt, face, size) > W - 26:
            raise ValueError(txt)
        c.setFont(face, size)
        c.setFillColor(HexColor(color))
        c.drawString(x, H-y, txt)

    def body(x, y, width, txt, size=14.5):
        for row in simpleSplit(txt, "Helvetica", size, width):
            text(x, y, row, size)
            y += size * 1.33
        return y

    def header(section, title, sub):
        text(43, 40, "AURA AUDIO    /    AMP-01     +     P0     /     "+section, 12, accent, True)
        text(870, 40, "ENGINEERING HOLD     /     14 DEC 2026", 12, rust, True)
        line(43, 53, W-43, ink, 1.7)
        text(43, 99, title, 34, ink, True)
        text(43, 127, sub, 16, blue)

    def footer(page, source):
        line(43, 784, W-43)
        text(43, 806, source, 11.4, blue)
        text(959, 806, "NO FABRICATION", 11.4, rust, True)
        text(1102, 806, page, 11.4, ink, True)
        c.showPage()

    header("DESIGN REVIEW", "One supervisor for two amplifiers",
           "Keep the protection hardware near the amplifiers. The removable USB front panel remains a status and control client.")
    text(43, 165, "01    /    PCB ALLOCATION", 13, blue, True)
    text(282, 165, "KiCad top view    /    120 x 80 mm assumed    /    Scale varies with printing", 12, blue)
    fill(43, 184, 648, 432, "#F7FAFB")
    for x, y, w, h in ((0,0,26,80), (94,0,26,80), (30,0,24,14), (66,66,24,14)):
        fill(43+x*5.4, 184+y*5.4, w*5.4, h*5.4, "#E1F1ED")
    for x, y, w, h in ((26,0,4,80), (90,0,4,80), (30,14,24,4), (54,0,4,18),
                        (66,62,24,4), (62,62,4,18)):
        fill(43+x*5.4, 184+y*5.4, w*5.4, h*5.4, "#FFEEE2")
    text(43, 638, "Green areas use separate returns. Orange bands reserve space on all four copper layers.", 13)
    text(43, 657, "Clearances, cable exits, mounting holes and component sizes still need review.", 13)
    x = 730
    for y, title, para in [
        (165, "02    /    The connector delay",
         "In the TI reference design, J28 reaches manual reset through R57 and C82. The nominal discharge to the guaranteed low level already exceeds the reset budget. The actual switching point is unknown."),
        (400, "03    /    Cable loss must stop release",
         "Study a normally closed shunt at each amplifier. An isolated loop would hold it open only while all permits are valid. The shunt must stay attached if the cable comes out. Prove its speed and the original switch operation before use."),
        (546, "04    /    Detect the first unsafe supply",
         "Monitor each amplifier and the XR18 separately. Accept only verified low-voltage warning signals. Compare the earliest rail or audio failure with the end of the output ramp. Keep mains and speaker currents off AMP-01.")]:
        text(x, y, title, 17, blue, True)
        end = body(x, y+27, 410, para)
        if end > y + 145:
            raise ValueError(title)
    lo, mid, hi = reference()["R57_C82_to_0p3_us"]
    def axis(us):
        return x + 5 + (us-80)*6.3
    line(axis(80), 310, axis(140), rule, 2)
    line(axis(lo), 310, axis(hi), rust, 7)
    fill(axis(100)-1, 286, 2, 48, accent)
    fill(axis(mid)-1.5, 298, 3, 24, rust)
    text(axis(100)-62, 281, "100 µs target", 12, accent, True)
    text(axis(mid)-7, 281, f"{mid:.1f} µs nominal", 12, rust, True)
    for us in (80, 100, 120, 140):
        text(axis(us)-7, 349, str(us), 11.5)
    text(x, 370, f"Calculated RC range {lo:.1f} to {hi:.1f} µs with part tolerances only.", 12, rust)
    fill(43, 686, W-86, 76)
    text(61, 715, "NEXT EVIDENCE", 13, accent, True)
    text(204, 715, "Identify the two board revisions and supply models. Check the installed R32, C82, R57 and J28 against the TI drawings.", 14)
    text(204, 739, "Use the last page for inventory and capture IDs. Leave speakers disconnected throughout characterization.", 14)
    footer("01 / 03", "TI SLAR129A sheets 1-3, SLAR130A, SLOU441 table 8, SLVS219E pp. 2-4 and SLASEA8A sections 9.4 and 11.    /    Calculations only")

    header("A0 + A1", "Inventory and capture record",
           "Use existing photos first. Leave the mixer and power supplies closed. Record unknowns explicitly and retain raw evidence locally.")
    text(43, 165, "A0    /    INSTALLED EQUIPMENT", 13, blue, True)
    text(763, 165, "Date __________________       Observer ____________________", 12)
    fill(43, 181, W-86, 29, ink)
    for col, name in zip((53, 446, 792), ("ITEM", "AMPLIFIER A", "AMPLIFIER B")):
        text(col, 201, name, 12, "#FFFFFF", True)
    for i, row in enumerate([
        "Board ID, revision and both photo IDs", "Mode, clock, C_START and output links",
        "U7 / S1 / R32 / R57 / C82 / J13 / R30 / J28",
        "Supply model, limits and available warning", "Input reference, returns and chassis bonds",
        "Space, cable exits and service access"
    ]):
        text(53, 235+i*33, row, 13)
        line(43, 243+i*33, W-43)
    text(53, 433, "XR18 revision, external warning candidate and evidence ID", 13)
    line(428, 435, W-43)
    text(43, 478, "A1    /    CAPTURE INDEX", 13, blue, True)
    text(305, 478, "After owner approval only. Qualified bench, rated dummy loads and differential probes. No live mains work.", 13, rust)
    fill(43, 493, W-86, 29, ink)
    for col, name in zip((53, 352, 505, 724, 934), ("EVENT", "LOAD / MODE", "TRACE ID / TIMEBASE", "FIRST UNSAFE NODE", "NOTES / MARGIN")):
        text(col, 513, name, 12, "#FFFFFF", True)
    for i, row in enumerate(["Stock amp, stable silent input", "XR18 loss, amp rails stable",
                             "Amp loss, source stable", "Simultaneous or staggered loss",
                             "S1, reset release and FAULT timing"]):
        text(53, 548+i*33, row, 13)
        line(43, 556+i*33, W-43)
    text(43, 725, "Stop if the reset point, reference, load rating or early-warning margin is uncertain. Never ground a bridged output.", 14, rust, True)
    text(43, 750, "Keep one full record per channel, load and event in the capture log. Attach raw and filtered traces, timing bounds and setup photographs.", 13)
    footer("03 / 03", "AMP-01    /    See BENCH.md for the test sequence, safety limits, analysis format and individual gate requirements.")
    c.save()

    # Keep vector shapes from KiCad, recolored for light paper.
    svg = (work/"plan.svg").read_text(encoding="utf-8")
    for paper, print_color in [("#C2C2C2", ink), ("#5994DC", rust), ("#F2EDA1", accent), ("#D0D2CD", ink)]:
        svg = svg.replace(paper, print_color)
    with pymupdf.open(stream=svg.encode(), filetype="svg") as board:
        vector = board.convert_to_pdf()
    with (pymupdf.open(stream=buf.getvalue(), filetype="pdf") as pages,
          pymupdf.open(stream=vector, filetype="pdf") as plan,
          pymupdf.open(work/"schematic.pdf") as schematic):
        pages[0].show_pdf_page(pymupdf.Rect(43,184,691,616), plan, 0)
        pages.insert_pdf(schematic, start_at=1)
        output.parent.mkdir(exist_ok=True, parents=True)
        pages.save(output, deflate=True, garbage=4)
    print("Wrote", output.name)
