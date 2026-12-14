"""P2 regression checks on serialized artifacts, independent of the design records."""
import csv,json,re,xml.etree.ElementTree as ET
from collections import Counter

from pathlib import Path
import cadquery as cq
from PIL import Image
import sexpdata as sexp
if not __debug__:raise RuntimeError('Run checks without -O')
root=Path(__file__).resolve().parents[1]
out=root/'output';chk=out/'checks';hw=root/'hardware'
def read(p):return p.read_text(encoding='utf-8-sig')
def table(p):return list(csv.DictReader(read(root/p).splitlines()))
def group(node,tag):return [k for k in node if isinstance(k,list) and str(k[0])==tag]
def item(node,tag):
    a,=group(node,tag)
    return a
log=[]
nets={}
doc=ET.parse(chk/'net.xml')
for net in doc.findall('nets/net'):
    name=net.get('name').lstrip('/')
    for n in net.findall('node'):
        key=n.get('ref'),int(n.get('pin'))
        assert key not in nets
        nets[key]=name
spec={
    'X2':'+15V +5V +5V RET_D RET_C -15V +48V',
    'X3':'+48V RET_C +15V RET_C -15V RET_C +7V +7V RET_D +5V +5V RET_D',
    'J1':'JACK_P BUS_RTN','A1':'JACK_P BUS_RTN BUS24','A2':'RAW5 RET_D +5V',
    'A3':'RAW7 RAWP RAWN RAWH RET_C +7V +15V -15V +48V',
    'U1':'BUS24 BUS_RTN RAW5 NC RET_D NC','U2':'BUS24 BUS_RTN AUX12 NC RET_C NC',
    'U3':'BUS24 BUS_RTN RAWP NC RET_C NC','U4':'BUS24 BUS_RTN RET_C NC RAWN NC',
    'U5':'BUS24 BUS_RTN RAWH MID24 RET_C NC','U6':'NC AUX12 RET_C RAW7 SET7',
    'R1':'SET7 RET_C','R2':'RAW5 RET_D','R3':'RAW7 RET_C'}
for i,s in enumerate(('RAWP RET_C','RET_C RAWN','RAWH MID24','MID24 RET_C'),1):
    spec['D'+str(i)]='NC '+s
    spec['R'+str(i+3)]='RAWN RET_C' if i==2 else s
for i,s in enumerate(('RAW5 RET_D','AUX12 RET_C','AUX12 RET_C','RAWP RET_C','RAWP RET_C',
    'RET_C RAWN','RET_C RAWN','RAWH MID24','MID24 RET_C'),1):spec['C'+str(i)]=s
for i,s in enumerate('RET_D +5V RET_C +7V +15V -15V +48V'.split(),1):spec['TP'+str(i)]=s
exp={(r,i):s for r,v in spec.items() for i,s in enumerate(v.split(),1)}
assert set(exp)==set(nets)
for k,s in exp.items():
    assert ('NC' if nets[k].startswith('unconnected-') else nets[k])==s,(k,s,nets[k])
for row in table('pinout.csv'):
    if row['connector'] in ['X2','X3','J1']:
        assert exp[row['connector'],int(row['pin'])]==row['schematic_net']
log.append(f'{len(nets)} terminals on {len(spec)} symbols match review vectors including all 19 OEM harness pins.')
import copper as cu
b=cu.b
assert not json.loads(read(hw/'XRPS-01.kicad_pro'))['board']['design_settings']['drc_exclusions']
zones=group(b,'zone');reserves=[a for a in zones if group(a,'keepout')]
assert len(reserves)==len(cu.reserves)==14
assert all(set(item(a,'layers')[1:])==set(cu.layers) for a in reserves)
assert sum('survey' in x for x in cu.reserves)==4
assert all(group(a,'filled_polygon') for a in zones if not group(a,'keepout'))
assert [cu.thick[l] for l in cu.layers]==[.070,.035,.035,.070]
assert len(cu.pads)==len(exp) and len(group(b,'segment'))>100
holes=[];done=set()
catalog={r:z['MPN'] for z in table('BOM.csv') for r in z['refs'].split()}
for fp in group(b,'footprint'):
    r=group(fp,'property')[0][2]
    assert r not in done and r in catalog
    done.add(r)
    assert len(group(fp,'pad'))==len(spec[r].split())
    if r[0] not in 'AT':
        comp=doc.find("components/comp[@ref='"+r+"']")
        assert catalog[r] and comp.findtext("fields/field[@name='MPN']")==catalog[r]
        assert group(fp,'model') and (hw/'libraries/models'/(fp[1].split(':')[1]+'.step')).exists()
    if r in ['X2','X3','J1']:
        assert fp[1]=='XRPS:'+catalog[r] and group(fp,'fp_circle')
    for pad in group(fp,'pad'):
        i=int(pad[1]);key=r+'.'+str(i)
        assert cu.net(pad)==nets[r,i]
        if not group(pad,'drill'):continue
        assert str(pad[2])=='thru_hole'
        _,x,y,rad=cu.barrels[key]
        if r[0]=='A':continue
        holes.append((x,y))
        if r[0] in 'XJ':
            u,v,d={'X2':(144,36.88-(i-1)*3.96,1.8),'X3':(144,66-(i-1)*2,.8),'J1':(8.02+(i-1)*3.96,38,1.7)}[r]
            assert abs(u-x)+abs(v-y)+abs(rad*2-d)<.0001
            assert (str(pad[3])=='rect')==(i==1)
        else:
            dx,dy=item(pad,'at')[1:3]
            if r!='U6':
                ax,ay=[(0,0),(5.08,0),(-7.62,20.32),(2.54,20.32),(12.70,20.32),(12.70,0)][i-1]
                assert abs(dx-(ay-10.16))+abs(dy-(2.54-ax))<.001
            else:assert abs(dx-1.7*(i-3))+abs(dy-.7)<.001
assert len(holes)==56 and done==set(spec)
vias=group(b,'via')
assert len(cu.barrels)-len(vias)==71
gap=min(cu.Point(x,y).distance(s)-cu.val(vias[int(idx[3:])],'size')/2 for k,s,d in cu.pads.values() if not d
        for idx,(_,x,y,_) in cu.barrels.items() if idx.startswith('via'))
assert gap>=.25
for l in cu.layers:
    a=cu.shapes['RET_C',l];v=cu.shapes['RET_D',l]
    assert a.distance(v)>=.9
for a,e in [('JACK_P','BUS24'),('RAW5','+5V'),('RAW7','+7V'),('RAWP','+15V'),('RAWN','-15V'),('RAWH','+48V')]:
    for layer in cu.layers:
        if (a,layer) in cu.shapes and (e,layer) in cu.shapes:assert cu.shapes[a,layer].distance(cu.shapes[e,layer])>.24
log.append('PCB pad nets and MPNs agree. X2, X3 and J1 hole centers, pin 1 and drills checked. No mounting drills.')
log.append(f"{len(group(b,'segment'))} segments, {len(vias)} vias, {len(zones)-len(reserves)} filled zones, {len(reserves)} four-layer keepouts. Minimum via edge to SMD land {gap:.3f} mm.")
log.append('C and D returns distinct. The input and output rails on opposite sides of A1, A2, A3 remain open. No bypass.')
erc=read(chk/'ERC.rpt');drc=read(chk/'DRC.rpt')
assert 'ERC messages: 0  Errors 0  Warnings 0' in erc
assert all('Found 0 '+a in drc for a in ['DRC violations','unconnected pads','Footprint errors'])
assert not re.findall(r'^\[',drc,re.M)
log.append('ERC 0. DRC 0. Unconnected 0. Schematic parity errors 0. No project exclusions.')
rows=table('output/checks/5V.csv')
assert len(rows)==12
delta=max(abs(float(a['loop_mohm_20C'])-float(z['loop_mohm_20C'])) for a,z in zip(rows[:6],rows[6:]))
assert delta<.1
log.append(f'5 V mesh sensitivity {delta:.3f} milliohm max. Copper estimate only.')
sol=cq.importers.importStep(str(out/'XRPS-01-P2-ENVELOPE.step'))
box=sol.val().BoundingBox()
assert abs(box.xlen-150)+abs(box.ylen-80)<.01 and -4.1<box.zmin<-3.9 and 18<box.zmax<18.2
pins=[a.BoundingBox() for a in sol.solids().vals() if a.BoundingBox().zmin<-.2]
assert len(pins)==len(holes)
for x,y in holes:assert sum(abs((a.xmin+a.xmax)/2-x)+abs((a.ymin+a.ymax)/2-y)<.01 for a in pins)==1
log.append(f'STEP {box.xlen:.1f} x {box.ylen:.1f} mm. All 56 modeled leads align with the corresponding pads.')
for k in ('top','bottom'):
    im=Image.open(out/'views'/(k+'.png'))
    assert 2370<=im.width<=2400 and 1410<=im.height<=1440
    log.append(f'{k} render {im.width} x {im.height} pixels.')
    im.verify()
for name in ('routing','schematic'):
    data=(out/'pdf'/('XRPS-01-P2-'+name+'.pdf')).read_bytes()
    assert data.startswith(b'%PDF-') and b'%%EOF' in data[-100:]
assert not any(p.suffix.lower() in ('.gbr','.drl','.gbrjob','.gbl','.gtl') for p in root.rglob('*'))
log.append('P2 digital checks only. NOT FOR FABRICATION. Open protection, fit, cables, operating limits, safety and independent review pending.')
report='\n'.join(log)+'\n'
(chk/'regression.txt').write_text(report,encoding='utf-8')
print(report)
