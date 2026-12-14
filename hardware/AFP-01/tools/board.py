"""AFP A board synthesis from KiCad XML connectivity and reviewed geometry."""
from lands import *
import subprocess, xml.etree.ElementTree as ET, math,sys, tempfile
X,Y=40,60
def pt(x,y):return f'{x+X:.5f} {y+Y:.5f}'
def at(x,y):return f'{x:.5f} {y:.5f}'
def stroke(w):return f'(stroke(width {w})(type default))'
def run(*args):subprocess.run(args,cwd=H,check=True)
run('kicad-cli','sch','export','netlist','--format','kicadxml','-o',str(A/'checks/net.xml'),'AFP-01.kicad_sch')
nets={}; ids={}; connects={}
for n in ET.parse(A/'checks/net.xml').findall('nets/net'):
    idx=int(n.get('code')); name=n.get('name')
    nets[idx]=name;ids[name.removeprefix('/')]=idx
    for k in n.findall('node'):connects[(k.get('ref'),k.get('pin'))]=idx
def link(id):return f'(net {id} "{nets[id]}")'
def text(t,x,y,s,side='F',a=0):
    return f'(gr_text "{t}"(at {pt(x,y)} {a})(layer "{side}.SilkS")(effects(font(size {s} {s})(thickness {max(.12,s*.16)})){"(justify mirror)" if side=="B" else ""}))'
def fp(d,board):
    p=d.part;r=p.ref if board else 'REF**';f=p.fp
    b=d.back and board
    side='B' if b else 'F'
    inv=-1 if d.back and not board else 1
    typ='through_hole' if d.back else 'smd'
    if f in ('Probe','M3','M2','Bridge'):typ='exclude_from_pos_files'
    if board and p.status=='DNP':typ+=' dnp'
    if board:
        out=[f'(footprint "AFP:{f}" (layer "{side}.Cu")(uuid {uid("fp"+r)})(at {pt(p.x,p.y)})(path "/{p.uuid}")']
    else:out=[f'(footprint "{f}"(version 20240108)(generator "afp")(layer "F.Cu")']
    for k,v in [('Reference',r),('Value',p.val if board else f),('MPN',p.mpn if board else ''),('Assembly',p.status if board else '')]:
        out.append(f'(property "{k}" "{v}"(at 0 0)(layer "{side}.Fab")(hide yes)(effects(font(size .8 .8)(thickness .12)) {"(justify mirror)" if b else ""}))')
    out.append(f'(attr {typ})')
    for layer,(x,y,w,h),t in [('Fab',d.body,.1),('CrtYd',d.court,.05)]:
        out.append(f'(fp_rect(start {at(x-w/2,y*inv-h/2)})(end {at(x+w/2,y*inv+h/2)}){stroke(t)}(fill none)(layer "{side}.{layer}"))')
    for x,y,u,v in d.silk:
        out.append(f'(fp_line(start {at(x,y*inv)})(end {at(u,v*inv)}){stroke(.15)}(layer "{side}.SilkS"))')
    if d.mark:
        x,y=d.mark
        out.append(f'(fp_circle(center {at(x,y*inv)})(end {at(x+.2,y*inv)}){stroke(.13)}(fill solid)(layer "{side}.SilkS"))')
    for k,x,y,w,h,drill,sh,paste,rat in d.pads:
        tp='smd' if drill is None else 'thru_hole' if k else 'np_thru_hole'
        layers='"*.Cu" "*.Mask"' if drill else '"F.Cu" "F.Mask"'+(' "F.Paste"' if paste else '')
        # Fig 5: flat outer heel, radius .8 on the inboard end, square-ended grounds.
        cast=f=='Pico2' and (k.isdigit() or k in ('D1','D2','D3'))
        if cast and p.map[k]!=G:sh='custom';w=h=1
        st=f'(pad "{k}" {tp} {sh}(at {at(x,y*inv)})(size {at(w,h)})'
        if drill:st+='(drill '+('oval '+at(*drill) if isinstance(drill,tuple) else str(drill))+')'
        st+=f'(layers {layers})'
        if sh=='roundrect':st+=f'(roundrect_rratio {rat})'
        if sh=='custom':
            a,b=(-.8,0) if k.startswith('D') else (0,-.8 if y>0 else .8)
            lo,hi=(-.8,1.6) if a or b<0 else (-1.6,.8)
            corners=[(lo,-.8),(hi,-.8),(hi,.8),(lo,.8)]
            points=''.join(f'(xy {i} {j})' if a else f'(xy {j} {i})' for i,j in corners)
            st+=f'(options(clearance outline)(anchor rect))(primitives(gr_circle(center {a} {b})(end {a+.8} {b})(width 0)(fill yes))(gr_poly(pts {points})(width 0)(fill yes)))'
        if board and k:
            idx=connects[r,k];st+=link(idx)
            assert nets[idx]=='/'+p.map[k] or (p.map[k]=='-' and nets[idx].startswith('unconnected-')),(r,k)
        out.append(st+')')
    for x,y,w,h in d.paste:
        out.append(f'(pad "" smd rect(at {at(x,y)})(size {at(w,h)})(layers "F.Paste"))')
    if d.model:
        out.append('(model "${KIPRJMOD}/libraries/models/'+d.model+'.step" (offset(xyz 0 0 0))(scale(xyz 1 1 1))(rotate(xyz 0 0 '+str(d.angle)+')))')
    return '\n'.join(out)+')\n'
out=['''(kicad_pcb(version 20240108)(generator "afp")
(general(thickness 1.6))(paper "A4")(title_block(title "AFP-01 | REAR = F")(rev "A REVIEW"))
(layers(0 "F.Cu" signal)(1 "In1.Cu" power)(2 "In2.Cu" power)(31 "B.Cu" signal)
(34 "B.Paste" user "B.Paste")(35 "F.Paste" user "F.Paste")(36 "B.SilkS" user "B.Silkscreen")(37 "F.SilkS" user "F.Silkscreen")
(38 "B.Mask" user)(39 "F.Mask" user)(40 "Dwgs.User" user "User.Drawings")(44 "Edge.Cuts" user)
(46 "B.CrtYd" user "B.Courtyard")(47 "F.CrtYd" user "F.Courtyard")(48 "B.Fab" user)(49 "F.Fab" user))
(setup(stackup
(layer "F.SilkS"(type "Top Silk Screen")(color "White"))(layer "F.Paste"(type "Top Solder Paste"))
(layer "F.Mask"(type "Top Solder Mask")(color "Black")(thickness .0144))
(layer "F.Cu"(type "copper")(thickness .035))
(layer "dielectric 1"(type "prepreg")(thickness .2104)(material "FR4")(epsilon_r 4.6))
(layer "In1.Cu"(type "copper")(thickness .0152))
(layer "dielectric 2"(type "core")(thickness 1.065)(material "FR4")(epsilon_r 4.6))
(layer "In2.Cu"(type "copper")(thickness .0152))
(layer "dielectric 3"(type "prepreg")(thickness .2104)(material "FR4")(epsilon_r 4.6))
(layer "B.Cu"(type "copper")(thickness .035))
(layer "B.Mask"(type "Bottom Solder Mask")(color "Black")(thickness .0144))
(layer "B.Paste"(type "Bottom Solder Paste"))(layer "B.SilkS"(type "Bottom Silk Screen")(color "White"))
(copper_finish "ENIG")(dielectric_constraints yes))
(pad_to_mask_clearance .035)(solder_mask_min_width .09)(aux_axis_origin 40 124))
(gr_rect(start 40 60)(end 220 124)(stroke(width .05)(type default))(fill none)(layer "Edge.Cuts"))''']
out.extend(map(link,nets))
for r,d in lands.items():
    (H/'libraries/AFP.pretty'/(d.part.fp+'.kicad_mod')).write_text(fp(d,False))
    out.append(fp(d,True))
for layer in ['In1.Cu','In2.Cu']:
    out.append(f'''(zone (net {ids[G]})(net_name "/GND")(layer "{layer}")(hatch edge 0.5)
(connect_pads yes(clearance .23))(min_thickness .2)(fill yes(thermal_gap .3)(thermal_bridge_width .3))
(polygon(pts(xy 40 60)(xy 220 60)(xy 220 124)(xy 40 124))))''')
if '--dry' not in sys.argv:
    from routes import build
    for n,l,w,x,y,u,v in build():
        if l==2:out.append(f'(via(at {pt(x,y)})(size {w})(drill .3)(layers "F.Cu" "B.Cu")(net {ids[n]}))')
        else:out.append(f'(segment(start {pt(x,y)})(end {pt(u,v)})(width {w})(layer "{"FB"[int(l)]}.Cu")(net {ids[n]}))')
    from legend import labels
    out.extend(text(*item) for item in labels())
(H/'AFP-01.kicad_pcb').write_text('\n'.join(out)+')\n',encoding='utf8')
run('kicad-cli','pcb','drc','--refill-zones','--save-board','--schematic-parity','-o',str(A/'checks/drc.rpt'),'AFP-01.kicad_pcb')
run('kicad-cli','sch','erc','-o',str(A/'checks/erc.rpt'),'AFP-01.kicad_sch')

