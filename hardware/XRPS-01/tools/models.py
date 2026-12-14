"""Original simplified solid envelopes. No imported models or fastener assumptions."""
from board import L,thn
import cadquery as cq
metal=(.72,.77,.80); dark=(.12,.155,.18); pcb=(.05,.30,.28)
def solid(w,d,h,x=0,y=0,z=0,r=0):
    s=cq.Workplane('XY').box(w,d,h,centered=(True,True,False)).translate((x,y,z))
    return s.edges('|Z').fillet(r) if r else s
def save(name):
    group=cq.Assembly(name=name)
    def add(shape,color):group.add(shape,color=cq.Color(*color))
    if name=='THN6':
        add(solid(25.4,25.4,9.4,z=.5,r=.55).edges('>Z').fillet(.32),metal)
        add(solid(24.8,24.8,.5,r=.4),dark)
        for x,y in thn:
            add(cq.Workplane('XY').circle(.5).extrude(-5.6).translate((x,-y,0)),metal)
        add(cq.Workplane('XY').circle(.73).extrude(.015).translate((-10.16,-2.54,9.9)),dark)
    elif name=='TSR3':
        add(solid(10.4,.95,16.5,0,1.48),pcb)
        add(solid(8.5,4.0,7.5,0,-1,7.9,.38),dark)
        add(solid(8.9,1.04,10,0,2.48,4),dark)
        for x in [-3.4,-1.7,0,1.7,3.4]:add(solid(.64,.64,5.7,x,.7,-3.3),metal)
    elif name=='DPAK':
        add(solid(6.2,6.65,2,2.2,0,.4,.25),dark)
        add(solid(6,5.3,.4,2.65),metal)
        for i in (-1,1):add(solid(4.25,.8,.47,-2.9,2.286*i),metal)
    else:
        w,d,h={'C1206':(3.2,1.6,1.8),'C1210':(3.2,2.5,2.5),'R1206':(3.2,1.6,.6),'R0805':(2,1.25,.55)}[name]
        add(solid(w-.8,d-.05,h-.08,z=.04),(.71,.47,.26) if name[0]=='C' else dark)
        for i in (-1,1):add(solid(.4,d,h,i*(w-.4)/2,0,0,.06),metal)
    group.export(str(L/'models'/(name+'.step')))
for n in ('THN6','TSR3','DPAK','C1210','R1206','R0805'):save(n)

