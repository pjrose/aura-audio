"""P2 routed secondary carrier only. External protection circuits open."""
from design import *
import xml.etree.ElementTree as ET

import math
nets={};lookup={}
for n in ET.parse(O/'checks/net.xml').findall('nets/net'):
    i=n.get('code')
    nets[i]=n.get('name')
    for u in n.findall('node'):lookup[(u.get('ref'),int(u.get('pin')))]=i
def link(i):return f'(net {i} "{nets[i]}")'
def xy(x,y):return f'{x+65:.4f} {130-y:.4f}'
def stroke(w):return f'(stroke(width {w})(type default))'
def box(x,y,w,h,layer='F.SilkS',lw=.15):
    return f'(gr_rect(start {xy(x,y+h)})(end {xy(x+w,y)}){stroke(lw)}(fill none)(layer "{layer}"))'
def text(t,x,y,s=.88,side='F.SilkS'):
    return f'(gr_text "{t}"(at {xy(x,y)})(layer "{side}")(effects(font(size {s} {s})(thickness {max(.14,s*.16)})){"(justify mirror)" if side=="B.SilkS" else ""}))'
def keepout(points,title):
    return f'(zone(net 0)(net_name "")(layers "*.Cu")(name "{title}")(hatch edge .5)(connect_pads(clearance 0))(min_thickness .2)(keepout(tracks not_allowed)(vias not_allowed)(pads not_allowed)(copperpour not_allowed)(footprints allowed))(fill(thermal_gap .3)(thermal_bridge_width .3))(polygon(pts'+''.join(f'(xy {xy(x,y)})' for x,y in points)+')))'
out=['''(kicad_pcb(version 20240108)(generator "xrps")
(general(thickness 1.6))(paper "A4")(title_block(title "XRPS-01  |  ROUTING STUDY")(rev "P2 - NOT FOR FABRICATION"))
(layers(0 "F.Cu" signal)(1 "In1.Cu" power)(2 "In2.Cu" power)(31 "B.Cu" signal)
(34 "B.Paste" user "B.Paste")(35 "F.Paste" user "F.Paste")(36 "B.SilkS" user "B.Silkscreen")(37 "F.SilkS" user "F.Silkscreen")
(38 "B.Mask" user)(39 "F.Mask" user)(40 "Dwgs.User" user "User.Drawings")(44 "Edge.Cuts" user)
(46 "B.CrtYd" user "B.Courtyard")(47 "F.CrtYd" user "F.Courtyard")(48 "B.Fab" user)(49 "F.Fab" user))
(setup(stackup
(layer "F.SilkS"(type "Top Silk Screen")(color "White"))(layer "F.Paste"(type "Top Solder Paste"))
(layer "F.Mask"(type "Top Solder Mask")(color "Blue")(thickness .01))
(layer "F.Cu"(type "copper")(thickness .07))
(layer "dielectric 1"(type "prepreg")(thickness .20)(material "FR4")(epsilon_r 4.6))
(layer "In1.Cu"(type "copper")(thickness .035))
(layer "dielectric 2"(type "core")(thickness .97)(material "FR4")(epsilon_r 4.6))
(layer "In2.Cu"(type "copper")(thickness .035))
(layer "dielectric 3"(type "prepreg")(thickness .20)(material "FR4")(epsilon_r 4.6))
(layer "B.Cu"(type "copper")(thickness .07))
(layer "B.Mask"(type "Bottom Solder Mask")(color "Blue")(thickness .01))
(layer "B.Paste"(type "Bottom Solder Paste"))(layer "B.SilkS"(type "Bottom Silk Screen")(color "White")))
(pad_to_mask_clearance .04)(aux_axis_origin 65 130))''',box(0,0,150,80,'Edge.Cuts',.05)]
out.extend(map(link,nets))
# Independent ports for unfinished circuits. PTH access only. No shunts.
holds={'Entry_port':(20,17),'GuardD_port':(12,14),'GuardC_port':(11,26)}
heads={'JS-4008-07':(5.6,28.36),'A2006WV-12P':(5.8,26),'B2P-VH':(7.86,9.6)}
ports={'Entry_port':[(-6,-5),(0,-5),(6,5)],
       'GuardD_port':[(-3,2),(0,-4),(3,2)],
       'GuardC_port':[(-3,10),(-3,5),(-3,-5),(-3,0),(0,-10),(3,10),(3,5),(3,-5),(3,0)]}
bodies={**holds,**heads,'THN6':(25.4,25.4),'TSR3':(10.4,7.2),'DPAK':(12.7,6.7),
        'Probe':(2,2),'C1210':(4.8,2.7),'C1206':(4.8,1.9),'R1206':(4.8,1.9),'R0805':(3.4,1.5)}
# THN, mirrored from bottom then rotated to point outputs east.
thn=[(-10.16,2.54),(-10.16,-2.54),(10.16,10.16),(10.16,0),(10.16,-10.16),(-10.16,-10.16)]
def pads(k):
    if k in ports:return [(a,-b,3.0,3.0,1.4) for a,b in ports[k]]
    if k=='JS-4008-07':return [(0,(i-3)*3.96,3.0,3.0,1.80) for i in range(7)]
    if k=='A2006WV-12P':return [(0,(i-5.5)*2,1.55,1.4,.80) for i in range(12)]
    if k=='B2P-VH':return [(-1.98,0,2.7,2.7,1.7),(1.98,0,2.7,2.7,1.7)]
    if k=='THN6':return [(a,b,2.4,2.4,1.30) for a,b in thn]
    if k=='TSR3':return [(-3.4+1.7*i,.7,1.45,2,1.15) for i in range(5)]
    if k=='DPAK':return [(-4.85,-2.286,3,1.6,0),(3,0,6.7,6.7,0),(-4.85,2.286,3,1.6,0)]
    if k=='Probe':return [(0,0,2,2,0)]
    return [(sign*(1.0 if k=='R0805' else 1.55),0,1.15 if k=='R0805' else 1.45,
             {'C1210':2.7,'C1206':1.9,'R0805':1.4,'R1206':1.9}[k],0) for sign in (-1,1)]
def make(r,p,on):
    k=p['fp'];x,y=p['pos'];w,h=bodies[k]
    if on:items=[f'(footprint "XRPS:{k}"(layer "F.Cu")(uuid {uid("pcb"+r)})(at {xy(x,y)})(path "/{uid(r)}")']
    else:items=[f'(footprint "{k}"(version 20240108)(generator "xrps")(layer "F.Cu")']
    for a,b in [('Reference',r if on else 'REF**'),('Value',p['val'] if on else k),('MPN',p['mpn'] if on else '')]:
        items.append(f'(property "{a}" "{b}"(at 0 0)(layer "F.Fab")(hide yes)(effects(font(size .8 .8)(thickness .12))))')
    typ='exclude_from_pos_files' if k in holds or k=='Probe' else 'through_hole' if k in ('THN6','TSR3') or k in heads else 'smd'
    items.append(f'(attr {typ})')
    for layer,extra in [('F.Fab',0),('F.CrtYd',.4)]:
        a=w/2+extra;b=h/2+extra
        ox,oy=(0,0)
        if layer=='F.Fab' and k in heads:
            a,b,ox,oy={'JS-4008-07':(2.5,14.13,-.3,-.05),'A2006WV-12P':(2.55,13,.35,0),'B2P-VH':(3.93,4.25,0,.55)}[k]
        items.append(f'(fp_rect(start {ox-a} {oy-b})(end {ox+a} {oy+b}){stroke(.05)}(fill none)(layer "{layer}"))')
    if k in holds or k in heads or k in ('THN6','TSR3'):
        a=w/2+.18;b=h/2+.18
        ox,oy=(0,0)
        if layer=='F.Fab' and k in heads:
            a,b,ox,oy={'JS-4008-07':(2.5,14.13,-.3,-.05),'A2006WV-12P':(2.55,13,.35,0),'B2P-VH':(3.93,4.25,0,.55)}[k]
        items.append(f'(fp_rect(start {ox-a} {oy-b})(end {ox+a} {oy+b}){stroke(.14)}(fill none)(layer "F.SilkS"))')
    for i,(a,b,s,t,d) in enumerate(pads(k),1):
        shape='rect' if not d and k!='Probe' or d and i==1 else 'oval' if s!=t else 'circle'
        lay=f'(drill {d})(layers "*.Cu" "*.Mask")' if d else '(layers "F.Cu" "F.Mask")' if k=='Probe' else '(layers "F.Cu" "F.Mask" "F.Paste")'
        net=link(lookup[r,i]) if on else ''
        items.append(f'(pad "{i}" {"thru_hole" if d else "smd"} {shape}(at {a} {b})(size {s} {t}){lay}{net})')
    if k in heads:
        a,b={'JS-4008-07':(-2.22,-11.88),'A2006WV-12P':(-1.65,-11),'B2P-VH':(-1.98,-2.32)}[k]
        items.append(f'(fp_circle(center {a} {b})(end {a+.31} {b}){stroke(.16)}(fill solid)(layer "F.SilkS"))')
    if k in ['THN6','TSR3']:
        a,b=(-11.9,2.54) if k=='THN6' else (-4.65,.7)
        items.append(f'(fp_circle(center {a} {b})(end {a+.24} {b}){stroke(.12)}(fill solid)(layer "F.SilkS"))')
    if k not in holds and k!='Probe':
        items.append('(model "${KIPRJMOD}/libraries/models/'+k+'.step"(offset(xyz 0 0 0))(scale(xyz 1 1 1))(rotate(xyz 0 0 0)))')
    return '\n'.join(items)+')'
def build():
    for r,p in parts.items():
        k=p['fp'];x,y=p['pos'];w,h=bodies[k]
        save(L/'XRPS.pretty'/(k+'.kicad_mod'),make(r,p,False))
        out.append(make(r,p,True))
        if k in holds:
            if r=='A1':
                for dy,t in [(4,'A1'),(1,'INPUT CUT'),(-1,'OPEN')]:out.append(text(t,x,y+dy,.9))
            if r=='A2':
                for dy,t in [(5,'A2'),(-1,'D OPEN')]:out.append(text(t,x,y+dy,.84))
            if r=='A3':
                out.append(text('A3 OPEN',x,y-7.5,.83))
                for dy,t in [(10,'7'),(5,'+15'),(0,'48'),(-5,'-15')]:out.append(text(t,x,y+dy,.8))
        elif k in heads:
            if r=='J1':
                out.extend([text('J1   DC',x,y-6.5),text('+24',x-2,y+6.3),text('RTN',x+2,y+6.3)])
            else:
                out.append(text(r,x-5.3,y,1))
                out.append(text('1',x-4.75,y+(11.88 if r=='X2' else 11),1))
                out.append(text('7' if r=='X2' else '12',x-4.75,y-(11.88 if r=='X2' else 11),.84))
                if r=='X3': out.append(box(x+2.15,y-9.7,.32,19.4))
        elif k=='THN6':
            label={'U1':'5 V  /  D','U2':'12 V  /  C','U3':'+15 V','U4':'-15 V','U5':'P48'}[r]
            out.append(text(r+'    '+label,x,y+14.45 if y>30 else y-14.4,.9))
            out.append(keepout([(x+a,y+b) for a,b in [(-8.6,-13),(8.6,-13),(8.6,13),(-8.6,13)]],r+' isolation reserve'))
        elif k=='Probe':out.append(text(p['val'].replace('RET_',''),x+2.6 if r=='TP4' else x,y+2.65 if r=='TP4' else y+2.25,.84))
        elif k=='TSR3':
            out.append(keepout([(x-5,y+.8),(x+5,y+.8),(x+5,y+3.6),(x-5,y+3.6)],'U6 back'))
            out.append(text('U6   7 V',x+14,y+8,.9))
            for left,right in ((-5,-2.9),(-.5,.7),(2.7,5)):
                out.append(keepout([(x+left,y-3.6),(x+right,y-3.6),(x+right,y-2),(x+left,y-2)],'U6 pad escape '+str(left)))
        elif k=='DPAK':
            out.append(text(r,x-5,y,.87))
            out.append(text('K',x+5.3,y-4.25,.82))
        else:out.append(text(r,x,y-(h/2+1.02),.84))
    out.append(keepout([(92,43),(128.95,43),(128.95,44.5),(92,44.5)],'D to C reservation'))
    with (ROOT.parent/'mechanical/photo_estimates.csv').open() as f:
        p=[(float(a['x_mm']),float(a['y_mm'])) for a in csv.DictReader(f) if a['frame']=='OEM' and a['feature'] in 'ABCD']
    assert len(p)==4
    for i,(x,y) in enumerate(p):
        out.append(keepout([(x+6.25*math.cos(a*math.pi/12),y+6.25*math.sin(a*math.pi/12)) for a in range(24)],'survey '+str(i)))
        out.append(f'(gr_circle(center {xy(x,y)})(end {xy(x+3.1,y)}){stroke(.18)}(fill none)(layer "F.SilkS"))')
        out.append(text('ABC?'[i],x,y,1.2))
    out.extend([text('AURA   /   XRPS-01    P2',29,76,1.2),text('24 V DC    /    NOT FOR FABRICATION',45,2.5,1.0),
                text('ROUTING STUDY',92,2.5,1.0),text('XRPS-01    /    P2    /    NOT FOR FABRICATION',75,44,2.4,'B.SilkS'),
                text('PROTECTION REQUIRED    /    NO MOUNTING DRILLS',75,36,1.55,'B.SilkS'),
                text('CARRIER STUDY    /    DIMENSIONS ESTIMATED    /    NO MAINS',75,86,1.9,'Dwgs.User')])
    from routes import route
    route(parts,pads,out,xy,lookup,nets)
    save(H/'XRPS-01.kicad_pcb','\n'.join(out)+')')
if __name__=='__main__':build()

