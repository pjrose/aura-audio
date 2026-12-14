"""Add a review key around the unscaled KiCad vector plot. Requires freshly exported PDFs."""
from io import BytesIO
from pypdf import PdfReader,PdfWriter
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
import subprocess
from design import A
def annotate(side):
    bottom=side=='bottom'
    path=A/f'assembly-{side}.pdf'
    src=PdfReader(BytesIO(path.read_bytes()))
    if src.metadata and src.metadata.title and 'placement' in src.metadata.title:raise ValueError('Run KiCad exports first')
    page=src.pages[0]
    w,h=float(page.mediabox.width),float(page.mediabox.height)
    assert abs(w/mm-297)<.1 and abs(h/mm-210)<.1
    data=BytesIO()
    c=Canvas(data,pagesize=(w,h))
    navy='#162e43';blue='#017777';red='#b43519';light='#aec1ca'
    def text(x,y,s,size=9,color=navy,bold=False):
        c.setFillColor(HexColor(color));c.setFont('Helvetica-Bold' if bold else 'Helvetica',size)
        c.drawString(x*mm,h-y*mm,s)
    def line(x,y,u,v,col=light,weight=.55):
        c.setStrokeColor(HexColor(col));c.setLineWidth(weight);c.line(x*mm,h-y*mm,u*mm,h-v*mm)
    text(15,14,'A U R A   /   A U D I O       +       A F P - 0 1      /      R E V   A',9,blue,True)
    text(15,25,'Controls    /    B.Cu' if bottom else 'Electronics    /    F.Cu',20,navy,True)
    text(198,14,'ENGINEERING REVIEW    /    HOLD',10,red,True)
    text(198,23,'02    +    FRONT VIEW     /     J1 ON RIGHT' if bottom else '01    +    REAR VIEW     /     J1 ON LEFT',9,navy,True)
    line(15,31,282,31,navy,1)
    x0=77 if bottom else 40
    # Front and rear plots use the same physical top edge, viewed head-on.
    def tag(x,y,col,name,above=True):
        xx=x0+x
        yy=y+60
        lab=47 if above else 139
        end=lab+2 if above else lab-4
        line(col+2,end,xx,54 if above else 132,blue)
        line(xx,54 if above else 132,xx,yy,blue)
        c.setStrokeColor(HexColor(blue));c.setLineWidth(.8)
        c.circle(xx*mm,h-yy*mm,1.4*mm,stroke=1,fill=0)
        text(col,lab,name,8.6,blue,True)
    if bottom:
        for args in [(15,26,35,'SW1   /   MUTE'),(26.4,13.21,94,'4x  M2  OLED'),(92.13,12.71,154,'J2   /   1 = VSS'),(148,24,213,'ENC1   /   FLAT'),(15,49,38,'SW2   /   DNP',False),(68,32,117,'OLED   /   WINDOW CENTRE',False),(151.175,38.25,207,'ENC1   /   1 = GND',False)]:tag(*args)
        notes=[
            ('01   /   Fit on this side',['J2 socket, SW1 and ENC1 enter from the front.','Solder on F. Register the bushing before soldering.','Leave SW2 empty with the standard enclosure.']),
            ('02   /   Display stack',['Socket pin 1 on the right when viewing the glass.','Support the module on four insulated spacers.','Check standoff height and tail clearance first.']),
            ('03   /   Stop before power',['Inspect OLED revision and jumper continuity.','R14 open, R15 closed, R18 open, R1 open.','Never apply 5 V to the logic pin.'])]
    else:
        for args in [(3.6,17,20,'J1   /   USB-C'),(17.12,27.69,57,'U1   /   1'),(52,18,93,'U1   /   PICO 2'),(75,19,137,'SWD'),(87.87,12.71,168,'J2   /   1 = VSS'),(165,32,232,'SW1'),(15,36,25,'U4   /   AUX'),(24,48,66,'U5   /   5 V'),(40,35,104,'U2   /   A + B'),(85,23,148,'U3   /   BOOST'),(92,20,192,'JP1   /   OPEN'),(165,49,245,'SW2   /   DNP')]:
            tag(*args,above=args[-1] not in ['U4   /   AUX','U5   /   5 V','U2   /   A + B','U3   /   BOOST','JP1   /   OPEN','SW2   /   DNP'])
        notes=[
            ('01   /   SMT before controls',['U1 native socket points left. Never plug it in.','Inspect TP1-3, shell joints and U5 exposed pad.','Check J1 slots and both independent CC paths.']),
            ('02   /   First power',['Use a protected USB fixture on J1 with J2 empty.','Keep JP1 open until the display has been checked.','TP18 probes the upstream side of the link.']),
            ('03   /   Reference frame',['180 x 64 mm. View from inside the enclosure.','Position CSV origin is the lower left on this side.','Drill and plot files use KiCad absolute coordinates.'])]
    line(15,147,282,147)
    for i,(head,rows) in enumerate(notes):
        x=15+90*i
        text(x,156,head,11,navy,True)
        for j,s in enumerate(rows):text(x,163+5*j,s,8.8)
    line(15,182,282,182)
    text(15,193,'A4   /   1:1   /   mm      +      Print at actual size. Check 100 mm between end ticks.',9,navy,True)
    line(182,193,282,193,navy,1)
    for x in range(182,283,10):line(x,193,x,190 if x in [182,282] else 191.5,navy)
    c.save();data.seek(0)
    writer=PdfWriter();copy=writer.add_page(page)
    copy.merge_page(PdfReader(data).pages[0])
    writer.add_metadata({'/Title':f'AFP-01 A placement {side} REVIEW'})
    writer.write(path)
    subprocess.run(['pdftoppm','-r','360','-png','-singlefile',path,A/f'placement-{side}'],check=True)
if __name__=='__main__':
    for side in ('top','bottom'):annotate(side)
