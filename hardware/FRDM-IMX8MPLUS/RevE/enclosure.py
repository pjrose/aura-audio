"""Aura Audio | STEP-95022 B1 enclosure, Rev E. CadQuery 2.8.0, mm.
Origin: left front PCB corner at top copper. Front is -Y.
"""
from pathlib import Path
import cadquery as cq
import os,sys
from math import *
W=cq.Workplane
os.chdir(Path(__file__).parent)
holes=[(4.5,4.5),(115.5,25),(115.5,125.5),(4.5,125.5)]
split=2.1
floor=-12
roof=20
T=2.6
# Three optional through-bolts or M3 male/female standoff positions.
bolt_points=[holes[0],holes[2],holes[1]]
stations=(22,108)
engagement=.20  # radial interference per side during insertion, mm
def box(x,y,z,w,d,h):
    return W().box(w,d,h).translate((x,y,z))
def rounded(x,y,z,w,d,h,r):
    return box(x,y,z,w,d,h).edges('|Z').fillet(r)
def flip(s):
    return s.rotate((60,0,0),(60,1,0),180)
def side(s,sign):
    return s if sign>0 else s.mirror('YZ',(60,0,0))
def plate(lo,hi,lid):
    # 2.0 mm front wall to minimize the setback at short plugs.
    body=rounded(60,65.25,(hi+lo)/2,128.9,136.1,hi-lo,5.8)
    # Rev E: 45-degree chamfer on the bed-contact edge instead of a fillet.
    # A fillet meets the bed tangentially, so the first layers overhang and
    # curl; a chamfer prints cleanly and hides PETG elephant's foot.
    body=body.faces('>Z' if lid else '<Z').edges().chamfer(1.0)
    inner=rounded(60,65,(hi+lo)/2+(-T if lid else T),121.6,131.6,hi-lo,3)
    return body.cut(inner)
def edge_cut(x0,x1,z0,z1,y):
    return box((x0+x1)/2,y,(z0+z1)/2,x1-x0,10,z1-z0).edges('|Y').fillet(1.35)
def apertures(s):
    # Plug boot clearance. Close neighbours share the opening where a web
    # would be too thin to survive handling. Open in the direction of assembly.
    # Rev E: USB-C windows widened (12.45 -> 13.30 and +0.2 on USB-C 2) so
    # wider plug boots seat fully. Receptacles sit 1.6 mm behind the face.
    fronts=[(7.2,20.5,-3.25,6.55),(22.35,43.5,-3.25,6.55),
            (45.85,62.55,-1.65,8.1),(64.55,84.9,-2.3,8.5),
            (82.2,119.05,-1.45,15.6)]
    for x0,x1,z0,z1 in fronts:
        s=s.cut(edge_cut(x0,x1,z0,z1,-3))
    s=s.cut(edge_cut(96.65,111.2,-3.65,6.9,132))
    return s.cut(box(122,66.1,1.2,10,21,8.8).edges('|X').fillet(2))
def prism(y,width,points):
    return W('XZ',origin=(120,y+width/2,0)).polyline(points).close().extrude(width)
def rim(s,lid):
    # Four interrupted tongue-and-groove joints. Exterior remains continuous.
    # X in each section measures outward from the PCB edge. Z=0 at top copper.
    for sign in (-1,1):
        for y in stations:
            if lid:
                # Inner skirt, 1.75 thick, supported 45-degree transition.
                recess=prism(y,34,[(0,1),(2.7,1),(2.7,10),(0,12.7)])
                # Lead-in chamfer and shallow receiver for the rounded bead.
                lead=prism(y,32,[(2.5,2),(3.3,2),(2.7,2.8),(2.5,2.8)])
                groove=prism(y,13,[(2.5,3.54),(2.7,3.54),(3.17,4.14),
                                  (3.17,4.55),(2.7,5.15),(2.5,5.15)])
                for c in (recess,lead,groove): s=s.cut(side(c,sign))
            else:
                guide=prism(y,33.3,[(.8,1.5),(2.37,1.5),(2.37,5.65),
                                  (1.97,6.05),(1.2,6.05),(.8,5.65)])
                guide=guide.edges('|Z').fillet(.45)
                tip=2.7+engagement
                bead=prism(y,10,[(2.25,3.36),(2.37,3.36),(tip,3.99),
                                 (tip,4.19),(2.37,4.9),(2.25,4.9)])
                bead=bead.edges('|Y and >X').fillet(.15)
                s=s.union(side(guide,sign)).union(side(bead,sign))
                # A pick or fingernail fits under the lid without touching the PCB.
                notch=box(124.5,y,2.3,3,15,3.4).edges('|X').fillet(1.6)
                s=s.cut(side(notch,sign))
    return s
def drill_lid(s):
    for x,y in bolt_points:
        s=s.cut(W('XY',origin=(x,y,roof-1)).circle(1.8).extrude(T+2))
        s=s.cut(cq.Solid.makeCone(1.8,2.15,.35,(x,y,roof+T-.35)))
    return s
def sleeve():
    return W().circle(3.25).circle(1.8).extrude(roof).edges('%Circle').chamfer(.2)
def vents(s,lid):
    # Rounded slots, uninterrupted ribs across both axes.
    z=roof+T/2 if lid else floor-T/2
    locations=[(x,y) for x in (19.5,46.5,73.5,100.5)
               for y in (range(17,114,8) if lid else range(33,100,11))
               if lid or (x in (46.5,73.5))]
    tool=W('XY',origin=(0,0,z-3)).pushPoints(locations).slot2D(21,3.6).extrude(6)
    return s.cut(tool)
def build(lid):
    s=plate(split+.10,roof+T,True) if lid else plate(floor-T,split-.10,False)
    s=rim(apertures(s),lid)
    if not lid:
        for x,y in holes:
            foot=W('XY',origin=(x,y,floor)).circle(3.4).extrude(-1.6-floor)
            root=cq.Solid.makeCone(4.35,3.4,2,(x,y,floor))
            s=s.union(foot).union(root)
            s=s.cut(W('XY',origin=(x,y,-10.4)).circle(1.375).extrude(9.5))
            s=s.cut(cq.Solid.makeCone(1.375,1.875,.5,(x,y,-2.1)))
    return vents(s,lid)
def gauge():
    g=rounded(60,65,.6,120,130,1.2,4.5)
    g=g.cut(rounded(60,65,0,102,112,5,4))
    for x,y in holes:
        g=g.cut(W('XY',origin=(x,y,-1)).circle(1.765).extrude(4))
    return g.cut(box(60,0,0,12,5,6))
def save(name,s):
    p=s.val()
    assert len(p.Solids())==1 and p.isValid(),name
    print(name,round(p.Volume()/1000,1),'cm3',flush=True)
    p.exportStep(name+'.step')
    p.exportStl(name+'.stl',tolerance=.03,angularTolerance=.12,relative=False)
    cq.exporters.export(p,name+'.3mf',tolerance=.03,angularTolerance=.12)
if __name__=='__main__':
    save('Gauge',gauge())
    save('Sleeve',sleeve())
    tray=build(False)
    plain=build(True)
    lid=drill_lid(plain)
    save('Tray',tray.translate((0,0,T-floor)))
    for name,part in [('Lid',lid),('Plain-Lid',plain)]:
        save(name,flip(part).translate((0,0,roof+T)))
    # One opposing pair of rim joints at actual spacing.
    for name,part in [('Tray',tray.translate((0,0,T-floor))),
                      ('Lid',flip(lid).translate((0,0,roof+T)))]:
        save('Test-'+name,part.intersect(box(60,108,20,140,38,55)))
    assembly=cq.Assembly(name='RevE')
    assembly.add(tray,name='Tray',color=cq.Color(.18,.26,.34))
    assembly.add(lid,name='Lid',color=cq.Color(.14,.48,.56))
    assembly.export('Assembled.step')

