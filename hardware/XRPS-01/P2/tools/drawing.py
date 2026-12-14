"""Routing and interface review, directly from refilled KiCad artwork. No print scale."""
from copper import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as c
pdf=Canvas(str(dst/'pdf/XRPS-01-P2-routing.pdf'),pagesize=(1191,842))
pdf.setTitle('XRPS-01   /   P2     Copper and connectors     ·     NOT FOR FABRICATION')
ink='#112740';muted='#455C70';red='#AA3C28';light='#E9EFF3';sky='#DBE6ED'
colors={'BUS24':'#C85319','JACK_P':'#C85319','BUS_RTN':'#455C70','RET_D':'#3366A1','RET_C':'#128375',
    '+7V':'#A26303','AUX12':'#A26303','RAW7':'#A26303','SET7':'#A26303','RAW5':'#A6295F','+5V':'#A6295F',
    '+15V':'#52328C','RAWP':'#52328C','RAWN':'#1971B0','-15V':'#1971B0','MID24':'#9A371E','RAWH':'#9A371E','+48V':'#9A371E'}
def label(x,y,t,size=12,color=ink,bold=0,center=False):
    pdf.setFont('Helvetica-Bold' if bold else 'Helvetica',size)
    pdf.setFillColor(c(color))
    (pdf.drawCentredString if center else pdf.drawString)(x,y,t)
def rect(x,y,w,h,color):
    pdf.setFillColor(c(color));pdf.rect(x,y,w,h,stroke=0,fill=1)
def header(num,title,sub):
    label(44,800,'AURA AUDIO     /     XRPS-01      +      P2                                          ENGINEERING REVIEW      /      '+num,11,muted,1)
    label(912,800,'NOT FOR FABRICATION   /   NO POWER',11,red,1)
    label(44,752,title,31,ink,1);label(45,725,sub,14,muted)
    rect(44,54,1103,1,sky)
    label(44,32,'24 V DC study     /     A1, A2 and A3 are open. No protection, mounting drills or chassis connection. No physical verification.',12,red,1)
def geometry(g,color,fill=True):
    for p in sh.get_parts(g):
        path=pdf.beginPath()
        for ring in [p.exterior,*p.interiors]:
            path.moveTo(*ring.coords[0])
            for x,y in list(ring.coords)[1:]:path.lineTo(x,y)
            path.close()
        pdf.setStrokeColor(c(color));pdf.setFillColor(c(color))
        pdf.drawPath(path,stroke=int(not fill),fill=int(fill),fillMode=0)
def layer(i,x,y,title):
    l=layers[i]
    label(x,y+290,'0'+str(i+1)+'     '+title,15,ink,1)
    label(x+437,y+290,l+'   /   '+str(round(thick[l]*1000))+' µm',11,muted,1)
    pdf.saveState();pdf.translate(x,y);pdf.scale(3.43,3.43)
    rect(0,0,150,80,light)
    for (k,m),geo in shapes.items():
        if l==m:geometry(geo,colors.get(k,'#8999A6'))
    for k,x1,y1,r in barrels.values():
        pdf.setFillColor(c('#FFFFFF'));pdf.circle(x1,y1,r,stroke=0,fill=1)
    pdf.setLineWidth(.14);pdf.setDash([.75,.55],0)
    for g in reserves.values():geometry(g.intersection(box(0,0,150,80)),'#8495A3',False)
    pdf.setDash([]);pdf.setLineWidth(.11)
    for r,(a,b,w,h) in bodies.items():
        if not r.startswith(('U','A','X','J')):continue
        pdf.setStrokeColor(c(ink));pdf.rect(a,b,w,h)
        if r.startswith('U') or r.startswith('A'):
            rect(a+w/2-2.2,b+h/2-1.45,4.4,2.9,'#FFFFFF')
            label(a+w/2,b+h/2-.72,r,2,ink,1,True)
    pdf.setStrokeColor(c(ink));pdf.setLineWidth(.17);pdf.rect(0,0,150,80);pdf.restoreState()
header('01 / 02','Copper by layer','All four views look down from the component side. Colors group related nets across the open protection ports. Dashed lines mark copper keepouts.')
for j,(k,t) in enumerate([('BUS24','24 V'),('BUS_RTN','Input return'),('RET_D','D return'),('RET_C','C return'),('+5V','5 V'),('+7V','12 / 7 V'),('+15V','+15 V'),('-15V','-15 V'),('+48V','48 V / mid')]):
    rect(45+j*123,700,13,9,colors[k]);label(65+j*123,700,t,11,ink,1)
for i,t in enumerate(['Components and 5 V distribution','Input and secondary returns','24 V bus and output routing','Return paths and output branches']):
    layer(i,[45,630][i%2],[388,65][i//2],t)
pdf.showPage()
header('02 / 02','XR18 harness interfaces','Looking down on the component side, pin 1 is at the top of each row in this study. Cable order, latch side and chassis clearance remain open.')
for r,x,n,desc,sub in [('X2',45,7,'JS-4008-07','Board-in loom   /   3.96 mm pitch'),('X3',605,12,'A2006WV-12P','Vertical header   /   2.00 mm pitch')]:
    label(x,673,r+'     '+desc,21,ink,1);label(x,648,sub,14,muted)
    u,v,w,h=bodies[r];scale=12;ox=x+66;oy=423
    rect(ox+(u-144)*scale,oy-h*scale/2,w*scale,h*scale,sky)
    if r=='X3':rect(ox+25,oy-116,10,232,'#8FA8BA')
    for j in range(n):
        k,shape,d=pads[r+'.'+str(j+1)];cy=oy+(shape.centroid.y-(25 if n==7 else 55))*scale
        rad=(shape.bounds[3]-shape.bounds[1])*scale/2;col=colors[k]
        if j==0:rect(ox-rad,cy-rad,2*rad,2*rad,col)
        else:pdf.setFillColor(c(col));pdf.circle(ox,cy,rad,fill=1,stroke=0)
        pdf.setFillColor(c('#FFFFFF'));pdf.circle(ox,cy,d*scale/2,fill=1,stroke=0)
        label(x+7,cy-4,str(j+1),12,ink,1)
        label(x+116,cy-4,k.replace('RET_','Return '),13,col,1)
        label(x+202,cy-4,'D' if k in ('+5V','RET_D') else 'C',11,muted)
    label(x+6,611,'Pin',10,muted,1);label(x+116,611,'Net',10,muted,1);label(x+202,611,'Domain',10,muted,1)
    detail=([('Board end','Seven crimp tails solder into the PCB.','1.80 mm holes at 23.76 mm total span.'),
      ('Cable','Q81-00000-98176, 150 mm, 18 AWG.','Use a separate verified assembly.'),
      ('Main board','JS-1121-07 mates to JS1120-07.','Keep the original loom on the old PSU.')] if n==7 else
      [('Board end','Twelve 0.50 mm square posts.','0.80 mm holes at 22.00 mm total span.'),
      ('Key','Gray strip marks the HR cutout side.','Check the latch against a matching spare.'),
      ('Cable','Candidate ADC cable Q81-00000-04037.','Verify actual housing and continuity.')])
    for i,(head,a,m) in enumerate(detail):
        label(x+270,550-i*108,head,14,ink,1)
        label(x+270,528-i*108,a,12,muted);label(x+270,509-i*108,m,12,muted)
rect(45,185,1100,1,sky)
label(45,151,'J1    /    24 V DC only',16,ink,1);label(300,151,'JST B2P-VH     /     VHR-2N     /     SVH-21T-P1.1',14,ink,1)
label(45,121,'Pin 1 is west (positive input). Pin 2 is the input return. This pigtail connects to a separate DC inlet. The original PSU mains connector is absent.',13,muted)
label(45,92,'Dimensions are nominal. Neither the projected mounting pattern nor the harness coordinates are approved for manufacture.',13,muted)
pdf.showPage();pdf.save()
