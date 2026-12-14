"""Run after carrier STEP export. Coordinates in mm, looking into front, +Y up, +Z toward observer.
The seating plane is z=0. All purchased-part dimensions need incoming confirmation.
"""
import sys
from models import *
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parent/'tools'))
from design import mounts,oled_holes
import ezdxf
W,H=180,64
front=17.8
skin=2.25
wall=2.2
gap=.55
back=-10
plate=front-skin
shaft_x=148
sx=15
screen=68
stand=8.51+2.54
rear=1.6012
seat=10.33
nut_floor=seat+3.15
knob_z=front+2.5
def ring(x,y,z,r,ri,d):
    return cq.Workplane('XY').circle(r).circle(ri).extrude(d).translate((x,y,z))
mount=[(W-x,H-y) for x,y in mounts]
holes=[(W-x,H-y) for x,y in oled_holes]
def slab(z,d):
    return box(W/2,H/2,z,W+2*(gap+wall),H+2*(gap+wall),d).edges('|Z').fillet(4)
def shell(two):
    body=slab(back,front-back).cut(box(W/2,H/2,back-1,W+2*gap,H+2*gap,plate-back+1).edges('|Z').fillet(1.8))
    # Recess the nut, leave a thick annular bearer hidden by the knob.
    body=body.union(cyl(shaft_x,32,seat,14,plate-seat+.1)).cut(cyl(shaft_x,32,seat-1,5.0,14)).cut(cyl(shaft_x,32,nut_floor,10.65,10))
    body=body.cut(box(screen,32,plate-.5,80,21.4,6).edges('|Z').fillet(.9))
    # Side opening also clears cable overmold; uninterrupted bridge above.
    body=body.cut(box(W,46,-8.6,10,16,10.6).edges('|X').fillet(1))
    for x,y in mount:
        body=body.union(cyl(x,y,0,3.55,plate+.2)).cut(cyl(x,y,-.1,2.03,6)).cut(cyl(x,y,-.2,1.68,10))
    for y in ([32,15] if two else [32]):
        body=body.union(cyl(sx,y,12.6,6.8,plate-12.5)).cut(cyl(sx,y,12,3.76,10))
    return body
shell1=shell(False);shell2=shell(True)
cover=slab(back-2.6,2.6)
for x,y in mount:
    cover=cover.union(cyl(x,y,back-.1,3.35,-back-rear+.1)).cut(cyl(x,y,back-3,1.75,15))
# Extra rear stop supports key force without loading switch terminals.
cover=cover.union(cyl(15,32,back-.1,2.85,-back-rear+.05))
cover=cover.union(cyl(15,15,back-.1,2.85,-back-rear+.05))
travel=.55
button=cyl(sx,32,7.40,3.5,front+travel-7.40).union(cyl(sx,32,front+travel,5.45,1.45).edges('>Z').fillet(.45))
# Groove and split retaining washer keep head captive if face is tipped forward.
button=button.cut(ring(sx,32,11.1,4,2.85,1.20))
clip=ring(sx,32,11.2,5,2.97,1).cut(box(sx+3.5,32,11,7,5.45,2))
for name,obj in [('enclosure',shell1),('enclosure-select',shell2),('back',cover),('button',button),('clip',clip)]:
    assert obj.val().isValid() and len(obj.solids().vals())==1,name
    obj.val().exportStl(str(root/(name+'.stl')),tolerance=.025,angularTolerance=.08)
    obj.val().exportStep(str(root/(name+'.step')))
    print(name,round(obj.val().Volume(),1),flush=True)
# Nominal drilling pattern; separate depths in layer names, DXF uses lower left of carrier.
for opt in [False,True]:
    doc=ezdxf.new('R2010');doc.units=4;ms=doc.modelspace()
    for nm in ['THROUGH','FRONT_POCKET','REAR_BOSS','PCB_ONLY']:doc.layers.add(nm)
    def circle(x,y,r,layer='THROUGH'):ms.add_circle((x,y),r,dxfattribs={'layer':layer})
    def rect(x,y,w,h,r):
        t=2**.5-1
        ms.add_lwpolyline([(x+r,y,0),(x+w-r,y,t),(x+w,y+r,0),(x+w,y+h-r,t),(x+w-r,y+h,0),(x+r,y+h,t),(x,y+h-r,0),(x,y+r,t)],format='xyb',close=True,dxfattribs={'layer':'THROUGH'})
    rect(-gap-wall,-gap-wall,W+2*(gap+wall),H+2*(gap+wall),4);rect(28,21.3,80,21.4,.9)
    circle(shaft_x,32,5);circle(shaft_x,32,10.65,'FRONT_POCKET');circle(sx,32,3.76)
    if opt:circle(sx,15,3.76)
    for x,y in mount:circle(x,y,2.03,'REAR_BOSS')
    for x,y in holes:circle(x,y,1.2,'PCB_ONLY')
    doc.saveas(root/('front-panel'+('-select' if opt else '')+'.dxf'))
panel=box(screen,31.79,stand,89.2,44,1)
parts=[]
def add(name,shape,color):parts.append((name,shape,color))
for i,(x,y) in enumerate(holes):
    panel=panel.cut(cyl(x,y,stand-.2,1.25,2))
    add('M2 spacer '+str(i),ring(x,y,0,2.25,1.12,stand),dark)
    add('M2 screw '+str(i),cyl(x,y,stand-15,1,16).union(cyl(x,y,stand+1,2,1.5)),metal)
    add('M2 nut '+str(i),ring(x,y,-rear-1.6,2.15,1.01,1.6),dark)
for i in range(20):
    x=92.13-i*2.54
    panel=panel.cut(cyl(x,51.29,stand-.2,.5,2))
    add('Header contact '+str(i+1),box(x,51.29,8.51-5.84,.635,.635,10.92),pin)
add('Newhaven substrate',panel,'#125b45')
add('Header insulator',box(screen,51.29,8.51,50.8,2.54,2.54),black)
add('Bezel and glass',box(screen,31.19,stand+1,89,29.6,2.47),black)
add('Inactive aperture',box(screen,32,stand+3.47,76.78,19.18,.03),'#212834')
add('Flex envelope',box(screen,22,stand-2.5,56,11,2.5),'#965126')
add('Lock washer',ring(shaft_x,32,nut_floor,7,4.9,.6),metal)
add('3-8 nut',cq.Workplane('XY').polygon(6,15.5).circle(4.9).extrude(3.2).translate((shaft_x,32,nut_floor+.6)),metal)
knob=cyl(shaft_x,32,knob_z,25,20).edges('>Z').fillet(1.2).cut(cyl(shaft_x,32,knob_z-.5,3.2,13))
knob=knob.cut(cq.Workplane('XZ').circle(1.55).extrude(26).translate((shaft_x,32,knob_z+5)))
add('Knob 50 envelope',knob,'#b4bac0')
add('Plunger',button,dark);add('Retainer',clip,dark)
for i,(x,y) in enumerate(mount):
    add('Insert '+str(i),ring(x,y,0,2,1.5,5.8),pin)
    add('M3 screw '+str(i),cyl(x,y,back-2.6,1.5,18).union(cyl(x,y,back-4.4,2.9,1.8)),metal)
add('Back',cover,dark);add('Face',shell1,'#191c22')
assembly=cq.Assembly(name='AFP-01 A REVIEW')
for name,shape,color in parts:assembly.add(shape,name=name,color=cq.Color(color))
# KiCad includes 0.085 mm underside paste/model elevation with this stack. Align seating faces.
carrier=cq.importers.importStep(str(root/'carrier.step')).val()
loc=cq.Location((W,0,-.085),(0,1,0),180)
assembly.add(carrier,loc=loc,name='AFP-01 carrier')
assembly.export(str(root/'assembly.step'))
print('Assembly exported',flush=True)
# Broad-phase filtering and exact common volume for clearances at interfaces.
import itertools
# Kilo catalogue p9, nominal interference-free fit with a reduced face gap.
# Profile includes underside counterbore and screw axis. No knurl or threads.
z=front+1.6
profile=[(0,0),(15.875,0),(11.7475,2.10),(11.7475,14.4),(10.9,15.1),(10.9,15.875),(0,15.875)]
kilo=cq.Workplane('XZ').polyline(profile).close().revolve(360,(0,0),(0,1)).translate((shaft_x,32,z))
kilo=kilo.cut(cyl(shaft_x,32,z-.1,8.9916,4.0878)).cut(cyl(shaft_x,32,z-.1,3.175,13.054))
kilo=kilo.cut(cq.Workplane('XZ').circle(1.75).extrude(-14).translate((shaft_x,32,z+7.239)))
kilo.val().exportStep(str(root/'kilo-envelope.step'))
# Optional key represented by the same body and post envelope at the second footprint.
other=[e for e in parts if e[0] not in ('Face','Knob 50 envelope')]+[
    ('Knob OESL',kilo,metal),('Face select',shell2,'#191c22'),
    ('Plunger select',button.translate((0,-17,0)),dark),('Clip select',clip.translate((0,-17,0)),dark),
    ('SW2 body',box(15,15,0,12,12,4.4).union(cyl(15,15,4.4,3.55,2.9)),dark)]
from preview import render
for seq,name in [(parts,'enclosure.png'),(other,'enclosure-select.png')]:
    # Carrier hidden behind front face. Include a connector shell in the aperture.
    render(seq+[('J1 envelope',box(176.3,46,-4.9,7.35,8.94,3.2),metal)],name)
fixture=[('Carrier',cq.Workplane(obj=carrier.moved(loc)),''),
         ('Overmould example',box(192.8,46,-7.3,24,14,8),'')]
test=parts+fixture
def overlap(a,b):
    return all(getattr(a,k+'max')>getattr(b,k+'min')+.001 and getattr(b,k+'max')>getattr(a,k+'min')+.001 for k in 'xyz')
solids={n:[(s,s.BoundingBox()) for s in m.solids().vals()] for n,m,c in test}
count=0
hits=0
for na,nb in itertools.combinations(solids,2):
    if na.startswith('Header contact') and nb=='Header insulator':continue
    for a,ab in solids[na]:
        for b,bb in solids[nb]:
            if overlap(ab,bb):
                count+=1
                volume=a.intersect(b).Volume()
                if volume>.001:hits+=1;print('INTERFERENCE',na,nb,round(volume,4),'mm3',flush=True)
print('Standard solid pairs with overlapping bounds examined:',count,flush=True)
new=other[-5:]
count=0
for i,(a,shape,_) in enumerate(new):
    for b,body,_ in other[:-5]+new[:i]+fixture:
        for s in shape.solids().vals():
            for t in body.solids().vals():
                if overlap(s.BoundingBox(),t.BoundingBox()):
                    count+=1
                    v=s.intersect(t).Volume()
                    if v>.001:hits+=1;print('INTERFERENCE',a,b,round(v,4),'mm3')
print('Additional option solid pairs examined:',count,'Total interference flags:',hits)
assert not hits
