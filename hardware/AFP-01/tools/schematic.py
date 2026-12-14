"""Generate native KiCad schematic and library. Run from anywhere."""
from design import *
import json,re
root=uid('sheet')
out=[]; lib={}
def prop(name,value,x,y,hide=False):
    return f'(property "{name}" "{value}" (at {x:.4f} {y:.4f} 0) (effects (font (size 1.27 1.27)) {"(hide yes)" if hide else ""}))'
def note(x,y,msg,h=1.5):
    out.append(f'(text "{msg}" (exclude_from_sim no)(at {x} {y} 0)(effects(font(size {h} {h}))(justify left))(uuid {uid(msg)}))')
def box(x,y,w,h,txt):
    out.append(f'(rectangle(start {x} {y})(end {x+w} {y+h})(stroke(width 0.32)(type default))(fill(type none))(uuid {uid(txt+"box")}))')
    note(x+6,y+7,txt,2.3)
def kind(p,k):
    if p.ref=='U1':
        if k in ['36']:return 'power_out'
        if k=='40':return 'power_in'
        if k in ['4','5','17','19','30']:return 'input'
        if k in '21 22 24 25 26 27 29 31'.split():return 'output'
        if k.startswith('GP') or k in ('TP2','TP3'):return 'bidirectional'
    if p.ref in ('U2','U3','U4','U5'):
        if k in {'U2':['5','2'],'U3':['1','2'],'U4':['1','2'],'U5':['5','8','9','3','11']}[p.ref]:return 'power_in'
        if k in {'U2':['1','3'],'U3':['3'],'U4':['3'],'U5':['6','7','10']}[p.ref]:return 'input'
        if p.ref=='U2':return 'output'
        if k==('1' if p.ref=='U5' else '6'):return 'power_out'
    if p.ref=='J1' and k in ('A1','A4'):return 'power_out'
    if p.ref=='ENC1' and k in ['2','6']:return 'output'
    return 'passive'
def add(ref,x,y):
    p=P[ref]; n=len(p.ids)
    x=round(x/1.27)*1.27;y=round(y/1.27)*1.27
    sm=n<=2; name=p.fp
    w=3.81 if sm else 11.43
    l=(n+1)//2
    top=(l-1)*2.54
    h=top+(1.27 if sm else 3.81)
    pre=re.sub('[0-9]','',ref)
    body=f'(rectangle (start {-w} {h})(end {w} {-h})(stroke(width 0.254)(type default))(fill(type background)))'
    if name.startswith('C0') or name=='C1206':
        body=''.join(f'(polyline(pts(xy {a} 0)(xy {b} 0))(stroke(width 0.254)(type default))(fill(type none)))(polyline(pts(xy {b} -2.1)(xy {b} 2.1))(stroke(width 0.38)(type default))(fill(type none)))' for a,b in [(-w,-.6),(w,.6)])
    if name=='Bridge':body=''.join(f'(circle(center {a} 0)(radius 1.27)(stroke(width 0.25)(type default))(fill(type none)))' for a in [-2.54,2.54])
    if n==1:body='(circle(center -2.54 0)(radius 1.27)(stroke(width 0.3)(type default))(fill(type none)))'
    if n==0:body='(circle(center 0 0)(radius 1.5)(stroke(width 0.3)(type default))(fill(type none)))'
    pins=''; instances=''
    for i,(k,nm,net) in enumerate(zip(p.ids,p.names,p.nets)):
        side=-1 if i<l else 1
        a=(w+5.08)*side
        b=top-5.08*(i if side<0 else n-i-1)
        pins+=f'(pin {kind(p,k)} line(at {a} {b} {0 if side<0 else 180})(length 5.08)(name "{nm}"(effects(font(size 1.27 1.27))))(number "{k}"(effects(font(size 1.016 1.016)))))'
        instances+=f'(pin "{k}" (uuid {uid(ref+"."+k)}))'
        u,v=x+a,y-b
        if net=='-':
            out.append(f'(no_connect (at {u:.4f} {v:.4f})(uuid {uid(ref+"nc"+k)}))')
        else:
            j=u+side*3.81
            out.append(f'(wire(pts(xy {u:.4f} {v:.4f})(xy {j:.4f} {v:.4f}))(stroke(width 0)(type default))(uuid {uid(ref+"w"+k)}))')
            out.append(f'(label "{net}"(at {j:.4f} {v:.4f} {180 if side<0 else 0})(effects(font(size 1.27 1.27))(justify {"right" if side<0 else "left"} bottom))(uuid {uid(ref+"l"+k)}))')
    fp='AFP:'+name
    def fields(ref,val,x,y):
        return prop('Reference',ref,x,y-h-4.2)+prop('Value',val,x,y-h-1.9)+prop('Footprint',fp,x,y,True)+prop('Datasheet','',x,y,True)
    lib[name]=f'(pin_names(offset 0.762))(exclude_from_sim no)(in_bom yes)(on_board yes){fields(pre,name,0,0)}(symbol "{name}_0_1" {body})(symbol "{name}_1_1" {pins})'
    out.append(f'(symbol(lib_id "AFP:{name}")(at {x:.4f} {y:.4f} 0)(unit 1)(exclude_from_sim no)(in_bom yes)(on_board yes)(dnp {"yes" if p.status=="DNP" else "no"})(uuid {p.uuid}){fields(ref,p.val,x,y)+prop("MPN",p.mpn,x,y,True)+prop("Assembly",p.status,x,y,True)}{instances}(instances(project "AFP-01"(path "/{root}"(reference "{ref}")(unit 1)))))')
def grid(s,x,y,cols,dx=65,dy=14):
    for i,r in enumerate(s.split()):add(r,x+i%cols*dx,y+i//cols*dy)
note(18,19,'AFP–01   /   USB CONTROL SURFACE                                      A    •    ENGINEERING REVIEW',3.6)
box(16,27,197,120,'01   /   TYPE-C DEVICE     •     USB 2 FS')
add('J1',65,78);add('D1',154,56);add('D2',154,90)
grid('R1 R2',65,121,2,86)
note(22,139,'Bond SH directly. Independent Rd. No PD. Pin pairs join at J1. No external source.')
box(217,27,110,190,'02   /   SC1631')
add('U1',272,119)
note(223,201,'DO NOT CONNECT native Micro-B. Use J1 only.')
note(223,210,'BOOTSEL on U1. RUN to GND for reset.')
box(331,27,246,89,'03   /   PERIPHERAL POWER     •     DEFAULT OFF')
add('U4',383,60);add('U3',504,60)
grid('C6 R4 C4 R3 C7 C5',364,86,4,60,13)
note(337,110,'AUX_EN first. QOD tied to local OUT. Enable OLED after reset. No simultaneous host connections.')
box(331,120,246,97,'04   /   5 V BUCK-BOOST     •     FORCED PWM')
add('U5',380,162)
grid('L1 C8 C9 C10 C11 R5 R6 R7',453,145,2,79,14)
note(337,207,'PS/SYNC high. EP to PGND. R6 / R7 0.1%. REG_EN after AUX_SW settles.')
box(16,151,197,114,'05   /   QUADRATURE     •     256 EDGES PER TURN')
add('ENC1',65,186);add('U2',158,186)
grid('C2 C3 C1 R8 R9',49,219,3)
note(22,256,'Rear view. SW positions not connected. Check A leads B clockwise and low-level margin.')
box(217,221,360,114,'06   /   NEW HAVEN  256 × 64     •     4-WIRE SPI     •     OPTION 1')
add('J2',271,278);grid('JP1 C14 C12 C13 R10 R11 R12 R13',360,249,3,80,17)
note(334,300,'JP1 OPEN   /   Before fitting display check R14 OPEN, R15 CLOSED, R18 and R1 OPEN.',1.8)
note(334,311,'Never apply 5 V to pin 2. Verify BS and pin 1 at right viewed from glass. Disconnect before service.')
note(334,322,'J2M on display. Use insulating supports. Do not use factory jumper configuration.')
box(16,269,197,66,'07   /   TACTILE INPUTS     •     SW2 OPTIONAL')
add('SW1',65,300);add('SW2',156,300);grid('R14 R15',65,325,2,91)
box(16,339,376,65,'08   /   SERVICE     •     NO POWER INJECTION')
grid(' '.join('TP'+str(i) for i in range(1,19)),49,358,6,60,12)
grid(' '.join('H'+str(i) for i in range(1,11)),44,398,10,35)
assert len([v for v in out if v.startswith('(symbol(')])==len(P)
def libs(prefix):return '\n'.join(f'(symbol "{prefix}{k}" {v})' for k,v in lib.items())
(H/'libraries/AFP.kicad_sym').write_text('(kicad_symbol_lib(version 20231120)(generator "afp")'+libs('')+')')
(H/'AFP-01.kicad_sch').write_text(f'(kicad_sch(version 20231120)(generator "afp")(uuid {root})(paper "A2")(title_block(title "AFP-01  |  USB front panel")(rev "A REVIEW")(company "Aura Audio"))(lib_symbols {libs("AFP:")})\n'+'\n'.join(out)+'\n(sheet_instances(path "/"(page "1"))))',encoding='utf8')
for t,f in [('fp','AFP.pretty'),('sym','AFP.kicad_sym')]:
    (H/(t+'-lib-table')).write_text('('+t+'_lib_table\n  (version 7)\n  (lib (name "AFP")(type "KiCad")(uri "${KIPRJMOD}/libraries/'+f+'")(options "")(descr "AFP Rev A"))\n)\n')
rules=dict(min_clearance=.2,min_track_width=.2,min_via_diameter=.6,min_through_hole_diameter=.3,min_via_annular_width=.15,min_hole_clearance=.17,min_copper_edge_clearance=.4,min_hole_to_hole=.25)
(H/'AFP-01.kicad_pro').write_text(json.dumps(dict(meta=dict(filename='AFP-01.kicad_pro',version=1),board=dict(design_settings=dict(rules=rules,drc_exclusions=[],track_widths=[0,.2,.25,.5,.7],via_dimensions=[dict(diameter=.65,drill=.3)])),net_settings=dict(classes=[dict(name='Default',clearance=.2,track_width=.2,via_diameter=.65,via_drill=.3,diff_pair_width=.25,diff_pair_gap=.2)],meta=dict(version=3)),sheets=[[root,'Root']]),indent=2))
bom()

