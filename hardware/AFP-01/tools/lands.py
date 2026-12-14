from design import *
# Coordinates after placement on the board in electronics view.
class Land:
    def __init__(self,part):
        self.part=part
        self.pads=[]
        self.back=part.fp in ('EM14','B3F','SSW20')
        self.model=part.fp
        self.angle=0
        self.silk=[]
        self.paste=[]
        self.body=(0,0,1,1)
        self.mark=None
        self.make()
    def pad(self,k,x,y,w,h=None,d=None,shape='roundrect',paste=True,ratio=.15):
        self.pads.append((str(k),x,y,w,h or w,d,shape,paste,ratio))
    def make(self):
        p=self.part; f=p.fp; pad=self.pad
        if f=='Pico2':
            self.body=(0,0,51,21)
            self.court=(-.55,0,53.7,23.9)
            self.mark=(-25.6,12.35)
            self.model='rpi_pico2'; self.angle=-90
            for i in range(20):
                for k,s in [(i+1,1),(40-i,-1)]:
                    pad(k,-24.13+2.54*i,s*9.69,1.6,3.2,paste=False,ratio=.125)
                    self.paste.append((-24.13+2.54*i,s*9.69,2.20,3.80))
            for i in range(3):
                pad('D'+str(i+1),24.7,2.54*(1-i),3.2,1.6,ratio=.125)
            for k,(a,b) in enumerate([(10.5,46.5),(11.5,49.8),(9.5,49.8),(8,43),(8,40.5),(8,38),(11.5,30.5)],1):
                pad('TP'+str(k),25.5-b,10.5-a,1.5,1.5,ratio=.2)
            for k,a,b in [('A',7.775,49.5),('B',13.225,49.5),('C',8.075,46.47),('D',12.925,46.47)]:
                pad(k,25.5-b,10.5-a,1.8 if k in 'AB' else 1.45,1.1 if k in 'AB' else 1.05,shape='oval')
            self.silk=[(-25.6,-7,-25.6,7),(25.6,-7,25.6,-4.2),(25.6,4.2,25.6,7)]
        elif f=='USB4105':
            self.body=(0,0,7.35,8.94); self.court=(.46,0,8.9,10.3)
            self.model='USB4105';self.angle=90 # GCT
            for k,y in zip(p.ids[:-1],[-3.2,-2.4,-1.25,-.25,.25,1.25,2.4,3.2,3.2,2.4,1.75,.75,-.75,-1.75,-2.4,-3.2]):
                pad(k,3.68,y,1.15,.6 if abs(y)>2 else .3,ratio=.1)
            for s in [-1,1]:
                for a,b in [(3.105,1.7),(-1.075,1.4)]:pad('SH',a,4.32*s,b+.4,1,(b,.6),'oval')
                pad('',2.605,2.89*s,.65,d=.65,shape='circle')
            self.mark=(8.1,-4.1)
        elif f in ('SC6','SOT457','DBV'):
            self.body=(0,0,1.65,2.95); self.court=(0,0,4.25,3.5)
            self.model='SOT-23-6'; self.mark=(-1.35,-1.76)
            for i in range(3):
                for k,s in [(i+1,-1),(6-i,1)]:pad(k,s*1.3,.95*(i-1),1.1,.6)
            self.silk=[(-.5,-1.5,.5,-1.5),(-.5,1.5,.5,1.5)]
        elif f=='DSK':
            self.body=(0,0,2.5,2.5);self.court=(0,0,3.5,3.1);self.mark=(-1.25,-1.58)
            for i in range(5):
                for k,s in [(i+1,-1),(10-i,1)]:pad(k,s*1.15,.5*(i-2),.6,.25,ratio=.2)
            pad(11,0,0,1.2,2,ratio=.04,paste=False)
            self.paste=[(0,0,1.13,1.78)]
        elif f=='SRP4020':
            self.body=(0,0,4.06,4.45);self.court=(0,0,4.85,5.8)
            pad(1,0,-1.85,2.4,1.5);pad(2,0,1.85,2.4,1.5)
        elif f=='SSW20':
            self.body=(0,0,51.31,2.54);self.mark=(-26.2,0)
            for i in range(20):pad(i+1,2.54*(i-9.5),0,1.8,d=1.04,shape='rect' if not i else 'circle')
        elif f=='EM14':
            self.angle=180
            self.body=(0,-.62,14.25,14.76);self.mark=(-4.6,6.25)
            self.court=(0,-.5,15.5,16.5)
            for i in range(6):pad(i+1,(i-2.5)*1.27,6.25,1.04,1.55,.7,'rect' if not i else 'oval')
        elif f=='B3F':
            self.body=(0,0,12,12);self.court=(0,0,15.5,12.65);self.mark=(-6.7,4.5)
            for k,x,y in [(1,-1,1),(2,1,1),(3,1,-1),(4,-1,-1)]:pad(k,x*6.25,y*2.5,2.35,1.9,1.2,'oval')
            for s in [-1,1]:pad('',0,s*4.5,1.8,d=1.8,shape='circle')
        elif f in ('M2','M3','Probe'):
            self.model=None
            if f=='Probe':
                pad(1,0,0,1.4,shape='circle',paste=False)
                self.body=(0,0,1.5,1.5)
            else:
                d=3.4 if f=='M3' else 2.4
                pad('',0,0,d,d,d,'circle')
                t=6.9 if f=='M3' else 4.8
                self.body=(0,0,t,t)
        elif f=='Bridge':
            self.model=None;self.body=(0,0,2.6,1.55)
            for k in range(2):pad(k+1,1.4*(k-.5),0,1.1,1.5,paste=False)
        else:
            a,w,b,c,d={'R0603':(.825,.85,.95,1.6,.8),'C0603':(.85,.9,.95,1.6,.8),'C0805':(1,1.05,1.45,2,1.25),'C1206':(1.45,1.25,1.8,3.2,1.6)}[f]
            self.body=(0,0,c,d);self.court=(0,0,2*a+w+.5,b+.5)
            pad(1,-a,0,w,b);pad(2,a,0,w,b)
        if not hasattr(self,'court'):
            x,y,w,h=self.body;self.court=(x,y,w+.5,h+.5)
        if self.back:
            x,y,w,h=self.body
            for s in [-1,1]:self.silk.append((x-w/2,y+s*(h/2+.65 if f=='EM14' else h/2+.1),x+w/2,y+s*(h/2+.65 if f=='EM14' else h/2+.1)))
lands={r:Land(p) for r,p in P.items()}


