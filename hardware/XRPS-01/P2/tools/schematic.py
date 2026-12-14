"""KiCad P2 editable circuit study. Abstract blocks are explicitly on hold."""
from design import *
import json
pin_table()
defs={
 'Feed':([],['24V','RETURN']),
 'Entry':(['IN','RTN'],['OUT']),
 'Single':(['IN+','IN-','EN'],['OUT+','TRIM','OUT-']),
 'Dual':(['IN+','IN-','EN'],['OUT+','COM','OUT-']),
 'Buck':(['EN','IN','GND'],['OUT','TRIM']),
 'GuardD':(['IN','D'],['OUT']),
 'GuardC':(['7 IN','P IN','N IN','H IN','C'],['7 OUT','P OUT','N OUT','H OUT']),
 'Seven':([str(i) for i in range(1,8)],[]),'Twelve':([str(i) for i in range(1,13)],[]),
 'Cap':(['~'],['~']),'Res':(['~'],['~']),'Clamp':(['K'],['A']),'Probe':(['~'],[])}
def field(k,v,x,y,hide=False):
    return f'(property "{k}" "{v}" (at {x:.3f} {y:.3f} 0)(effects(font(size 1.17 1.17)){"(hide yes)" if hide else ""}))'
def line(points,width=.25,fill='none'):
    return '(polyline(pts'+''.join(f'(xy {x} {y})' for x,y in points)+f')(stroke(width {width})(type default))(fill(type {fill})))'
def rect(x,y,w,h):
    return f'(rectangle(start {x} {y})(end {x+w} {y+h})(stroke(width .23)(type default))(fill(type background)))'
def labels(ref,val,fp,x,y,mpn=''):
    return field('Reference',ref,x,y-2.1)+field('Value',val,x,y)+field('Footprint',fp,x,y,True)+field('Datasheet','',x,y,True)+field('MPN',mpn,x,y,True)
def gen(ref,k):
    left,right=defs[k]; small=k in ('Cap','Res','Clamp','Probe')
    w=2.54 if small else (5.08 if k in ('Seven','Twelve') else 10.16)
    h=1.27 if small else 2.54*max(len(left),len(right))
    y=-h-1.8
    graph=rect(-w,h,w*2,-h*2)
    if k=='Cap':
        graph=''.join(line([(s*w,0),(s*.55,0)])+line([(s*.55,-1.27),(s*.55,1.27)],.38) for s in [-1,1])
    if k=='Clamp':
        graph=line([(-w,0),(w,0)])+line([(-1.1,0),(1.1,1.27),(1.1,-1.27),(-1.1,0)],.22,'outline')+line([(-1.8,1.27),(-1.1,1.27),(-1.1,-1.27),(-.4,-1.27)])
        # NC lead remains visible for package audit.
        graph+=line([(0,-1.8),(0,-2.54)])
    if k=='Probe':
        graph='(circle(center -1.27 0)(radius 1.27)(stroke(width .26)(type default))(fill(type none)))'
    pins=[];num=0
    for side,names in [(-1,left),(1,right)]:
        for j,n in enumerate(names):
            num+=1
            order={'Single':[1,2,6,3,4,5],'Dual':[1,2,6,3,4,5],'Clamp':[2,3]}
            no=order[k][num-1] if k in order else num
            typ='passive'
            if k in ('Dual','Single','Buck'):
                if n in ('IN+','IN-','IN','GND'):typ='power_in'
                if n in ('OUT+','OUT-','OUT','COM'):typ='power_out'
                # U4 positive terminal is the return of the negative supply.
                # Reference connections do not define a driven voltage.
                if n in ('OUT-','OUT+'):typ='passive'
            if k in ('Entry','GuardC','GuardD','Feed') and side==1:typ='power_out'
            pins.append((no,'~' if k=='Clamp' else n,side*(w+3.81),2.54*(len(names)-1-2*j),0 if side==-1 else 180,typ))
    if k=='Clamp':pins.append((1,'~',0,-3.81,90,'passive'))
    # Outputs that share a reference must not become competing ideal sources in ERC.
    # Use distinct single-output symbol for the reversed isolated supply.
    body=f'(pin_names(offset .8))(exclude_from_sim yes)(in_bom yes)(on_board yes){labels(ref,k,"",0,y)}(symbol "{k}_0_1" {graph})(symbol "{k}_1_1" '
    for no,n,xp,yp,ang,typ in pins:
        length=1.27 if k=='Clamp' and no==1 else 3.81
        body+=f'(pin {typ} line(at {xp} {yp} {ang})(length {length})(name "{n}"(effects(font(size 1.12 1.12))))(number "{no}"(effects(font(size .9 .9)))))'
    return body+')',pins,y
libs={};out=[]
def note(x,y,msg,size=1.45):
    out.append(f'(text "{msg}" (exclude_from_sim yes)(at {x} {y} 0)(effects(font(size {size} {size}))(justify left))(uuid {uid(msg+str(x))}))')
def rule(x,y,u,v):
    out.append(f'(polyline(pts(xy {x} {y})(xy {u} {v}))(stroke(width .22)(type default))(fill(type none))(uuid {uid(str((x,y,u,v)))}))')
def symbol(ref,p):
    k=p['sym']
    if k=='Single':k={'U1':'Digital','U2':'Auxiliary','U4':'SingleN'}.get(ref,'SingleP')
    base='Single' if k in ('SingleP','SingleN','Digital','Auxiliary') else k
    body,pins,offset=gen(ref.rstrip('0123456789'),base)
    if base=='Single':
        body=body.replace('Single',k)
        current='OUT-' if k=='SingleN' else 'OUT+'
        for n in body.split('(pin passive line')[1:]:
            if f'(name "{current}"' in n or (k in ('Digital','Auxiliary') and '(name "OUT-"' in n):body=body.replace('(pin passive line'+n,'(pin power_out line'+n)
    libs[k]=body
    x,y=[round(a/1.27)*1.27 for a in p['sch']]
    inst=''
    for no,n,a,b,ang,typ in pins:
        net=p['nets'][no-1]; px=x+a;py=y-b
        token=ref+'.'+str(no)
        inst+=f'(pin "{no}"(uuid {uid(token)}))'
        if not net:
            out.append(f'(no_connect(at {px:.3f} {py:.3f})(uuid {uid("nc"+token)}))')
        else:
            j=px+(3.81 if a>0 else -3.81)
            out.append(f'(wire(pts(xy {px:.3f} {py:.3f})(xy {j:.3f} {py:.3f}))(stroke(width 0)(type default))(uuid {uid("wire"+token)}))')
            out.append(f'(label "{net}"(at {j:.3f} {py:.3f} {ang})(effects(font(size 1.16 1.16))(justify {"left" if a>0 else "right"} bottom))(uuid {uid("net"+token)}))')
    props=labels(ref,p['val'],'XRPS:'+p['fp'],x,y+offset,p['mpn'])
    out.append(f'(symbol(lib_id "XRPS:{k}")(at {x:.3f} {y:.3f} 0)(unit 1)(exclude_from_sim yes)(in_bom yes)(on_board yes)(dnp no)(uuid {uid(ref)}){props}{inst}(instances(project "XRPS-01"(path "/{sheet}"(reference "{ref}")(unit 1)))))')
note(15,17,'XRPS-01    /    Secondary power study',3.7)
note(242,17,'P2      |      NOT FOR FABRICATION      |      DO NOT CONNECT',2.2)
for x in (68,326):rule(x,26,x,263 if x==68 else 251)
for y in (26,263):rule(13,y,406 if y==26 else 297,y)
for y,t in [(32,'01     DIGITAL   /   D'),(86,'02     ADC FEED   /   C'),(145,'03     BIPOLAR   /   C'),(229,'04     PHANTOM   /   C')]:
    if y!=32:rule(71,y-5,267,y-5)
    note(74,y,t,1.8)
note(16,32,'24 V INPUT',1.9)
note(16,115,'A1  |  UV, OV, reverse,')
note(16,121,'inrush, current and latch.')
note(16,134,'AFTER CUTOUTS',1.75)
note(16,239,'TP1 only for +5 V return.')
note(16,245,'TP3 for all C outputs.')
note(16,251,'No bond to PE assumed.')
note(276,32,'SUPERVISION',1.8)
note(275,81,'All outputs default off.')
note(275,87,'Common fault shutdown')
note(275,93,'through isolated control.')
note(275,99,'No signal path defined yet.')
note(275,214,'+48 V last on, first off.')
note(275,220,'Check partial loss of rails')
note(275,226,'and stored energy.')
note(275,245,'A1 / A2 / A3 are open ports.')
note(275,251,'Protection absent. No bypass.')
note(333,32,'OUTPUTS   /   CHECK KEYING',1.8)
note(334,110,'X2.4 = D     /     X2.5 = C',1.7)
note(334,117,'Verify at both ends before use.')
note(334,222,'X3 key orientation pending verification.')
note(334,229,'X4 and PE outside this DC study.')
note(334,236,'M1, M2 chassis. M3, M4 return C.')
note(334,243,'No pad assignment from geometry.')
note(15,272,'U1 and U2 anchor D and C for ERC. Keep the returns separate. Review converter chaining,')
note(15,279,'input filtering and fault limits before capture freeze. See P2/README.md and pinout.csv.')
for ref,p in parts.items():symbol(ref,p)
def lib(prefix):return '\n'.join(f'(symbol "{prefix}{k}" {body})' for k,body in libs.items())
save(L/'XRPS.kicad_sym','(kicad_symbol_lib(version 20231120)(generator "xrps")'+lib('')+')')
save(H/'XRPS-01.kicad_sch',f'(kicad_sch(version 20231120)(generator "xrps")(uuid {sheet})(paper "A3")(title_block(title "XRPS-01  |  DC study  |  NOT FOR FABRICATION")(rev "P2")(company "Aura Audio"))(lib_symbols {lib("XRPS:")})\n'+'\n'.join(out)+'\n(sheet_instances(path "/"(page "1"))))')
for t,f in [('fp','XRPS.pretty'),('sym','XRPS.kicad_sym')]:
    save(H/(t+'-lib-table'),'('+t+'_lib_table\n (version 7)\n (lib (name "XRPS")(type "KiCad")(uri "${KIPRJMOD}/libraries/'+f+'")(options "")(descr "XRPS study"))\n)')
save(H/'XRPS-01.kicad_pro',json.dumps(dict(meta=dict(filename='XRPS-01.kicad_pro',version=1),board=dict(design_settings=dict(drc_exclusions=[],rules=dict(min_clearance=.25,min_copper_edge_clearance=.5))),net_settings=dict(classes=[dict(name='Default',clearance=.25,track_width=.5,via_diameter=.8,via_drill=.4)],meta=dict(version=3)),sheets=[[sheet,'Root']]),indent=2))

