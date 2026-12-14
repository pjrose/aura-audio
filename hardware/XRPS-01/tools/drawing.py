"""Construct full-size comparison sheets directly from the estimated points."""
from design import O,ROOT
import csv
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import landscape,A4
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth
c=canvas.Canvas(str(O/'pdf/XRPS-01-mounts.pdf'),pagesize=landscape(A4),invariant=True)
c.setTitle('XRPS-01   /   Mounting survey   /   NOT FOR FABRICATION')
navy='#142F45';blue='#006C78';soft='#EAF5F5';grey='#506D80';grid='#CCDFE3';warn='#A53C16';white='#FFFFFF'
def txt(x,y,t,sz=9,col=navy,strong=False,al=0):
    c.setFillColor(HexColor(col))
    c.setFont('Helvetica-Bold' if strong else 'Helvetica',sz)
    [c.drawString,c.drawCentredString,c.drawRightString][al](x*mm,y*mm,t)
def line(x,y,u,v,cl=grey,s=.24):
    c.setLineWidth(s*mm)
    c.setStrokeColor(HexColor(cl));c.line(x*mm,y*mm,u*mm,v*mm)
def box(x,y,w,h,cl):
    c.setFillColor(HexColor(cl));c.rect(x*mm,y*mm,w*mm,h*mm,fill=1,stroke=0)
def dim(a,b,y,base,t):
    for x in (a,b):
        line(x,base,x,y+(1 if base<y else -1),grey,.15)
        line(x-.95,y-.95,x+.95,y+.95,blue)
    line(a,y,b,y,blue)
    txt((a+b)/2,y+1.4,t,9,blue,True,1)
def vertical(y,h,x,to,t):
    c.saveState();c.translate(x*mm,y*mm);c.rotate(90)
    dim(0,h,0,x-to,t);c.restoreState()
def note(y,s):
    for t in s:
        assert stringWidth(t,'Helvetica',9)<63*mm,t
        txt(220,y,t);y-=4.5
rows=list(csv.DictReader((ROOT/'mechanical/photo_estimates.csv').open()))
for ix,frame in enumerate(['OEM','RSD']):
    d=[(float(r['x_mm']),float(r['y_mm'])) for r in rows if r['frame']==frame]
    w,h=d[0];p=d[1:];x=111-w/2;y=104-h/2
    txt(12,195,'AURA AUDIO     /     XRPS-01      +      MECHANICAL SURVEY                                  P1      /      13 DEC 2026',9,blue,True)
    txt(285,195,'0'+str(ix+1)+'    /    02',9,grey,True,2)
    txt(12,182,['Original PCB on its carrier','Replacement board at chassis points'][ix],22,navy,True)
    txt(285,182,'ESTIMATES    /    NOT FOR FABRICATION',10,warn,True,2)
    line(12,177,285,177,navy,.4)
    txt(12,170,'COMPONENT SIDE      /      AC AT LEFT      /      +X RIGHT      /      +Y UP      /      ALL DIMENSIONS IN mm',8,grey,True)
    box(x,y,w,h,soft)
    for dx in range(10,int(w),10):line(x+dx,y,x+dx,y+h,grid,.12)
    for dy in range(10,int(h),10):line(x,y+dy,x+w,y+dy,grid,.12)
    for a,b,u,v in [(0,0,w,0),(w,0,w,h),(w,h,0,h),(0,h,0,0)]:line(x+a,y+b,x+u,y+v,navy,.44)
    txt(x-1,y-4,'0, 0',8,grey,True,2)
    dim(x,x+w,y+h+8,y+h,f'{w:.1f}  outline')
    vertical(y,h,x-8,x,f'{h:.1f}  outline')
    dim(x+p[0][0],x+p[1][0],y-10,y,f'{p[1][0]-p[0][0]:.1f}  A to B   /   X')
    j=3 if ix else 2
    vertical(y+p[1][1],p[j][1]-p[1][1],x+w+7,x+w,f'{p[j][1]-p[1][1]:.1f}  B to {"CD"[ix]}   /   Y')
    for i,(a,b) in enumerate(p):
        u=x+a;v=y+b
        cl=warn if i==3 and not ix else blue
        line(u-2.6,v,u+2.6,v,cl,.32);line(u,v-2.6,u,v+2.6,cl,.32)
        txt(u+(-6 if a>w/2 else 6),v-1.3,'D ?' if cl==warn else 'ABCD'[i],11,cl,True,1)
    txt(111,108,['OEM    /    PCB to bracket','ISSUE 2    /    Direct chassis fit inferred'][ix],14,navy,True,1)
    txt(111,100,'Crosses show estimated centers only. Hole diameters unknown.',10,grey,False,1)
    txt(111,92,['D is hidden on p. 45. Its plotted position assumes a parallelogram.','C and D are partly obscured. Verify any bonding function.'][ix],9,warn,True,1)
    box(218,123,67,44,soft)
    txt(220,161,'BOARD COORDINATES',9,blue,True)
    for a,t in zip([220,257,281],['Mark','X','Y']):txt(a,154,t,9,grey,True,0 if a==220 else 2)
    for i,(a,b) in enumerate(p):
        yy=147-6.4*i
        line(220,yy+4.3,282,yy+4.3,grid)
        txt(220,yy,'ABCD'[i]+(' ?' if i==3 and not ix else ''),9,warn if i==3 and not ix else navy,True)
        for m,val in zip([257,281],[a,b]):txt(m,yy,f'{val:.2f}',9,navy,False,2)
    txt(220,114,'EVIDENCE',9,blue,True)
    note(108,(['XR18 service parts drawing, p. 45.','Isometric plane reconstructed using','the PCB edges and three centers.','The lettering is local to this sheet.','No link to M1 through M4 is verified.'] if not ix else
        ['RSD Sound photograph and XR18','assembly drawing, p. 46. Scaled by','A to B in X and A to D in Y. The','photograph alone does not confirm','those two spans.']))
    txt(220,78,'CROSS-CHECK',9,blue,True)
    note(72,(['A spare-board photo shows D. With','the same outline scale it gives spans','of about 139.0 by 70.7 mm. The left','X datum differs by up to 1.2 mm.'] if not ix else
        ['The independent module fit shifts','D by about 4 mm vertically from A.','Verify the chassis on a spare unit','before specifying any hole.']))
    txt(220,46,'DO NOT DRILL',9,warn,True)
    note(40,['Rounding indicates drawing precision','only. No manufacturing tolerance or','grounding scheme has been set.'])
    line(12,24,285,24,navy,.4)
    for i in range(5):box(12+10*i,15,10,2,navy if i%2==0 else grid)
    txt(12,10,'50 mm   /   A4 landscape at 100%',8,grey)
    txt(73,15,'Both views use their own lower-left origin. Do not transfer holes between sheets.',10,navy,True)
    txt(73,10,'See MECHANICAL.md for the scale assumptions, validation checks and the physical survey still required.',9,grey)
    c.showPage()
c.save()
