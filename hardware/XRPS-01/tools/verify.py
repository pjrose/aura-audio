"""P1 regression checks on serialized artifacts, independent of the design records."""
import csv,json,re,xml.etree.ElementTree as ET
from collections import Counter
from decimal import Decimal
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
    if row['connector'] in ['X2','X3']:
        assert exp[row['connector'],int(row['pin'])]==row['schematic_net']
log.append(f'{len(nets)} terminals on {len(spec)} symbols match review vectors including all 19 OEM harness pins.')
b=sexp.loads(read(hw/'XRPS-01.kicad_pcb'))
assert not any(group(b,k) for k in ['segment','via','arc'])
assert all(group(z,'keepout') for z in group(b,'zone'))
assert not json.loads(read(hw/'XRPS-01.kicad_pro'))['board']['design_settings']['drc_exclusions']
passed=set();holes=[];holds={'J1':2,'A1':3,'A2':3,'A3':9,'X2':7,'X3':12}
for fp in group(b,'footprint'):
    r=group(fp,'property')[0][2]
    assert r not in passed
    passed.add(r)
    x,y=item(fp,'at')[1:3]
    assert len(group(fp,'pad'))==(0 if r in holds else len(spec[r].split()))
    for pad in group(fp,'pad'):
        i=int(pad[1])
        assert item(pad,'net')[2].lstrip('/')==nets[r,i]
        if str(pad[2])=='thru_hole':
            assert r.startswith('U')
            dx,dy=item(pad,'at')[1:3]
            if r!='U6':
                # KiCad THN layout from pin 1, rotated with outputs on right.
                ax,ay=[(0,0),(5.08,0),(-7.62,20.32),(2.54,20.32),(12.70,20.32),(12.70,0)][i-1]
                assert abs(dx-(ay-10.16))+abs(dy-(2.54-ax))<.001
            else:assert abs(dx-1.7*(3-i))+abs(dy+.7)<.001
            holes.append((x+dx-65,130-y-dy))
assert passed==set(spec) and len(holes)==35
log.append(f'{len(nets)-sum(holds.values())} implemented pads agree with XML. No tracks, vias, mounting drills or fills.')
erc=read(chk/'ERC.rpt');drc=read(chk/'DRC.rpt')
assert 'ERC messages: 0  Errors 0  Warnings 0' in erc
assert 'Found 0 DRC violations' in drc and 'Found 55 unconnected pads' in drc
assert Counter(re.findall(r'^\[(\w+)\]',drc,re.M))=={'net_conflict':36,'unconnected_items':55}
assert Counter(re.findall(r': Footprint (\w+)',drc))==holds
assert drc.count('No pad found for pin')==36
log.append('ERC 0. DRC geometry 0. BLOCKED by 55 unconnected items and 36 missing pins in six holds. No DRC exclusions.')
rows=table('engineering/BOM.csv')
for variant,amount in [('A','508.56'),('B1','490.57'),('B2','414.11')]:
    subset=[z for z in rows if variant in z['options'].split()]
    assert sum(Decimal(z['ext_USD'] or '0') for z in subset)==Decimal(amount)
    if variant=='A':
        lookup={r:z['MPN'] for z in subset for r in z['refs'].split()}
        for comp in doc.findall('components/comp'):
            ref=comp.get('ref')
            assert ref in lookup
            mpn=comp.findtext("fields/field[@name='MPN']")
            if ref not in holds and not ref.startswith('TP'):assert mpn and mpn==lookup[ref],ref
for row in table('engineering/sources.csv'):
    v=lambda key:float(row[key])
    assert abs(v('wall_W')-v('inside_W')-v('outside_W')-v('useful_W'))<.001
    assert abs(v('bus_V')*v('low_line_A')-v('bus_load_W'))<.002
log.append('Priced subtotals, populated MPNs and power balance checked. Incomplete BOM.')
sol=cq.importers.importStep(str(root/'mechanical/XRPS-01-P1-ENVELOPE.step'))
box=sol.val().BoundingBox()
assert abs(box.xlen-150)+abs(box.ylen-80)<.01
assert -4.1<box.zmin<-3.9 and 18<box.zmax<18.2
pins=[a.BoundingBox() for a in sol.solids().vals() if a.BoundingBox().zmin<-.2]
assert len(pins)==len(holes)
for x,y in holes:
    assert sum(abs((a.xmin+a.xmax)/2-x)+abs((a.ymin+a.ymax)/2-y)<.01 for a in pins)==1
log.append(f'STEP {box.xlen:.1f} x {box.ylen:.1f} mm. Z {box.zmin:.2f} to {box.zmax:.2f} mm in export coordinates. All 35 modeled leads align with pads.')
for k in ('top','bottom'):
    im=Image.open(out/'views'/(k+'.png'))
    # KiCad ray tracer rounds the requested area to whole tiles.
    assert 2370<=im.width<=2400 and 1410<=im.height<=1440
    log.append(f'{k} render {im.width} x {im.height} pixels.')
    im.verify()
for name in ('mounts','schematic'):
    data=(out/'pdf'/('XRPS-01-'+name+'.pdf')).read_bytes()
    assert data.startswith(b'%PDF-') and b'%%EOF' in data[-100:]
assert not any(p.suffix.lower() in ('.gbr','.drl','.gbrjob','.gbl','.gtl') for p in root.rglob('*'))
log.append('P1 digital regression only. NOT FOR FABRICATION. Physical fit, waveform, temperature, safety and human review pending.')
report='\n'.join(log)+'\n'
(chk/'regression.txt').write_text(report,encoding='utf-8')
print(report)
