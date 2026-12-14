"""Drawing-based envelopes for purchased controls and power devices. Z=0 seating plane."""
from pathlib import Path
import cadquery as cq
dest=Path(__file__).resolve().parents[2]/'hardware/libraries/models'
metal='#c0c7ca'; dark='#26292b'; pin='#c1a271'; black='#121416'
def box(x,y,z,w,h,d):
    return cq.Workplane('XY').box(w,h,d,centered=(True,True,False)).translate((x,y,z))
def cyl(x,y,z,r,h):
    return cq.Workplane('XY').circle(r).extrude(h).translate((x,y,z))
def save(name,items):
    m=cq.Assembly(name=name)
    for i,(shape,c) in enumerate(items):m.add(shape,name=name+str(i),color=cq.Color(c))
    m.export(str(dest/(name+'.step')))
if __name__=='__main__':
    save('EM14',[(box(0,.62,.30,14.25,14.76,9.9).edges('|Z').fillet(.55),dark),
            (cyl(0,0,10.2,6,.13),metal),(cyl(0,0,10.33,4.76,9.53),metal),
            (cyl(0,0,19.86,3.175,9.52).cut(box(0,3.585,21.44,10,4,9)),metal)]
            +[(cyl((i-2.5)*1.27,-6.25,-2.88,.2285,3.18),pin) for i in [0,1,4,5]])
    save('B3F',[(box(0,0,0,12,12,3.85).edges('|Z').fillet(.9),dark),
            (box(0,0,3.85,11.9,11.9,.45).edges('|Z').fillet(.9),metal),
            (cyl(0,0,4.3,3.55,1.2),black),(box(0,0,5.5,3.8,3.8,1.8),black)]
            +[(box(i*6.25,j*2.5,-3.5,.32,1,4.4),metal) for i in [-1,1] for j in [-1,1]]
            +[(cyl(i*4.5,j*4.5,4.3,.65,.12),black) for i in [-1,1] for j in [-1,1]]
            +[(cyl(0,s*4.5,-1,.8,1),dark) for s in [-1,1]])
    socket=box(0,0,0,51.31,2.54,8.51)
    for i in range(20):socket=socket.cut(box(2.54*(i-9.5),0,1.3,.95,.95,7.3))
    save('SSW20',[(socket,black)]+[(box(2.54*(i-9.5),0,-2.64,.48,.32,2.64),pin) for i in range(20)])
    save('DSK',[(box(0,0,.04,2.5,2.5,.76),dark),(cyl(-.85,.85,.8,.17,.01),metal)]
          +[(box(s,1-.5*i,0,.52,.22,.15),metal) for s in [-1,1] for i in range(5)])
    save('SRP4020',[(box(0,0,.08,4.06,4.45,1.72).edges('|Z').fillet(.32),'#41434b')]
          +[(box(0,s*1.9,0,2,.8,.34),metal) for s in [-1,1]])
