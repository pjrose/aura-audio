"""Check KiCad STEP internals independent of enclosure booleans, against actual position export."""
import cadquery as cq
from pathlib import Path
import itertools, math, csv
root=Path(__file__).resolve().parents[1]
carrier=cq.importers.importStep(str(root/'mechanical/carrier.step')).val()
assembly=root/'artifacts/revA/assembly'
with (assembly/'all.csv').open() as f:pos={r['Ref']:(float(r['PosX']),float(r['PosY'])) for r in csv.DictReader(f)}
with (assembly/'smd.csv').open() as f:fit={r['Ref'] for r in csv.DictReader(f)}|{'ENC1','J2','SW1'}
parts={}
for shape in carrier:
    bb=shape.BoundingBox()
    if bb.xlen>170:board=shape;continue
    xy=((bb.xmax+bb.xmin)/2,(bb.ymax+bb.ymin)/2)
    ref=min(fit,key=lambda r:math.dist(xy,pos[r]))
    assert math.dist(xy,pos[ref])<1 and ref not in parts,(ref,xy)
    parts[ref]=(shape,bb)
assert len(parts)==41 and parts.keys()==fit
print(len(parts),'populated component models correlated with positions, SW2 omitted')
def gap(a,b):
    return math.hypot(*(max(0,getattr(a,k+'min')-getattr(b,k+'max'),getattr(b,k+'min')-getattr(a,k+'max')) for k in 'xyz'))
gaps=[]
for u,v in itertools.combinations(parts,2):
    a,ab=parts[u];b,bb=parts[v]
    lower=gap(ab,bb)
    if lower<1.0 or {u,v}=={'U1','D1'}:
        g=a.distance(b)
        gaps.append((g,u,v))
        print(u,v,round(g,4),'mm',flush=True)
print('All 820 component pairs screened, smallest clearance',min(gaps))
bad=[]
for name in ('ENC1','SW1','J2','J1','U1'):
    penetration=0
    for solid in parts[name][0].Solids():
        b=solid.BoundingBox()
        if b.zmin<1.514 and b.zmax>.001:
            penetration+=solid.intersect(board).Volume()
    if penetration>.001:bad.append(name)
    print('FR4 overlap',name,round(penetration,5),'mm3',flush=True)
assert not bad and min(gaps)[0]>.001,(bad,min(gaps))
print('No component overlap flagged in the screened geometry.')
