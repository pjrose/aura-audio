"""Read copper shapes from the KiCad 10 saved board. All layers viewed from top."""
from pathlib import Path
from collections import defaultdict
import sexpdata as sx
import shapely as sh
from shapely.geometry import Polygon,LineString,Point,box
root=Path(__file__).resolve().parents[1]
dst=root/'output'
b=sx.loads((root/'hardware/XRPS-01.kicad_pcb').read_text(encoding='utf8'))
def tags(n,k):return [a for a in n if type(a)==list and str(a[0])==k]
def one(n,k):return tags(n,k)[0]
def val(n,k):return one(n,k)[1]
def point(a):return (round(a[1]-65,5),round(130-a[2],5))
def pts(z):return [point(a) for a in one(z,'pts')[1:]]
def net(a):return val(a,'net').lstrip('/')
layers=['F.Cu','In1.Cu','In2.Cu','B.Cu']
thick={a[1]:val(a,'thickness') for a in tags(one(one(b,'setup'),'stackup'),'layer') if a[1] in layers}
geoms=defaultdict(list);reserves={};barrels={};pads={};bodies={}
for z in tags(b,'zone'):
    if tags(z,'keepout'):
        reserves[val(z,'name')]=Polygon(pts(one(z,'polygon')))
        continue
    for f in tags(z,'filled_polygon'):
        geoms[net(z),val(f,'layer')].append(Polygon(pts(f)).buffer(0))
for s in tags(b,'segment'):
    geoms[net(s),val(s,'layer')].append(LineString([point(one(s,k)) for k in ('start','end')]).buffer(val(s,'width')/2))
for f in tags(b,'footprint'):
    r=one(f,'property')[2];x,y=point(one(f,'at'))
    for rect in tags(f,'fp_rect'):
        if val(rect,'layer')=='F.Fab':
            a,c=one(rect,'start')[1:3];u,v=one(rect,'end')[1:3]
            bodies[r]=(x+a,y-v,u-a,v-c)
    for p in tags(f,'pad'):
        key=r+'.'+str(p[1])
        u,v=one(p,'at')[1:3];u+=x;v=y-v
        w,h=one(p,'size')[1:3]
        shape=box(u-w/2,v-h/2,u+w/2,v+h/2)
        if str(p[3])!='rect':
            d=(w-h)/2
            shape=LineString([(u-d,v),(u+d,v)]).buffer(h/2) if d else Point(u,v).buffer(w/2)
        hole=val(p,'drill') if tags(p,'drill') else 0
        pads[key]=(net(p),shape,hole)
        for l in (layers if hole else layers[:1]):geoms[net(p),l].append(shape)
        if hole:barrels[key]=(net(p),u,v,hole/2)
for i,v in enumerate(tags(b,'via')):
    x,y=point(one(v,'at'));barrels[f'via{i}']=(net(v),x,y,val(v,'drill')/2)
    for l in layers:geoms[net(v),l].append(Point(x,y).buffer(val(v,'size')/2))
shapes={k:sh.union_all(v) for k,v in geoms.items()}
