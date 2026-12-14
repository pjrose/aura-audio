from lands import *
import math,subprocess,os,shutil
def build():
    raw=[]; ops=[];done=set()
    def track(n,w,*pts,l=0):
        for (x,y),(u,v) in zip(pts,pts[1:]):
            raw.append((n,l,w,x,y,u,v))
    def via(n,x,y):
        raw.append((n,2,.65,x,y,x,y))
    def gvia(x,y,*pts):
        via(G,x,y);track(G,.35,(x,y),*pts)
    # Type C pin fold, TD+ joins behind, TD- under the socket.
    track('USB_DM',.2,(7.355,18.25),(6.5,18.25),(6.3,18.05),(6.3,17.45),(6.5,17.25),(7.355,17.25))
    track('USB_DP',.2,(7.355,17.75),(8.2,17.75),(8.4,17.95),(8.4,18.55),(8.6,18.75))
    for sign,n in [(-1,'USB_DM'),(1,'USB_DP')]:
        q=lambda x,y:(x,18+sign*y)
        track(n,.25,q(7.355,.75),q(8.6,.75),q(8.8,.95),q(10.1,.95),q(12.7,.95),
              q(13.85,.95),q(14.575,.225),q(15.25,.225),q(16.025,1),q(16.95,1))
        track(G,.4,q(7.355,3.2),q(7.355,3.745),q(6.78,4.32))
    # Continuous copper across each pair of flow-through pads.
    for n,y in [('CC1',9.35),('CC2',11.25)]:
        track(n,.2,(10.1,y),(12.7,y))
    done.update(['D2.4','D2.6'])
    for x,y,u,v in [(8.6,15.4,7.355,15.6),(8.6,20.6,7.355,20.4),(13.6,18,12.7,18),(13.7,10.3,12.7,10.3)]:
        via(V,x,y);track(V,.35,(x,y),(8.35,y),(8.15,v),(u,v)) if y!=v else track(V,.35,(x,y),(u,v))
        ops.append(('PAD',V,2,x,y,x,y,0,'VIA'))
    done.update('J1.A4 J1.B9 J1.A9 J1.B4 D1.5 D2.5'.split())
    gvia(9.25,18,(10.1,18))
    for n,y,t in [('CC1',16.75,16.6),('CC2',19.75,19.9)]:
        track(n,.2,(7.355,y),(8.15,y),(8.3,t))
        ops.append(('PAD',n,0,8.3,t,8.3,t,0,'J1.'+n))
    gvia(20.65,19.25,(20.25,18.85),(20.25,18))
    done.update('J1.A5 J1.B5 J1.A1 J1.A12 J1.B1 J1.B12 D1.2 U1.TP1'.split())
    # Short, symmetric LX loops. Escape EP on solid copper to adjacent vias.
    for s,n in [(-1,'LX2'),(1,'LX1')]:
        track(n,.24,(22.85,48+.5*s),(22,48+.5*s))
        track(n,.48,(22,48+.5*s),(21.25,48+1.25*s),(20.65,48+1.85*s),(19.4,48+1.85*s))
    track(G,.24,(22.85,48),(24,48))
    gvia(24,46.35,(24,48),(24,49.65));via(G,24,49.65)
    done.update(['U5.3','U5.11'])
    track(E,.24,(22.85,47),(22.6,47),(22.25,46.65))
    track(E,.5,(22.25,46.65),(22.25,45.5),(21.55,44.8),(21.55,43.5),(21.55,40.7))
    track(S,.24,(22.85,49),(22.85,49.7))
    track(S,.5,(22.85,49.7),(22.85,52.5))
    track(S,.24,(25.15,48),(25.15,48.5))
    track(S,.24,(25.15,48),(27.65,48))
    done.update(['U5.8','U5.5','U5.7','U5.1','C11.1'])
    # Ground stitching, hardware isolation (no shunts under washers).
    for x in range(12,175,10):
        if x not in (52,):via(G,x,1)
        via(G,x,63)
    for y in [10,25,37,47,53]:via(G,1,y)
    for y in range(11,57,10):via(G,179,y)
    for x,y in [(4,11),(4,24),(15,23),(38,46),(50,41),(60,54),(104,45),(125,35),(145,26),(131,52),(96,33)]:
        via(G,x,y)
    for r,d in lands.items():
        p=d.part
        for k,a,b,w,h,dr,shape,*_ in d.pads:
            x=p.x+a;y=p.y+b;z=2 if dr else 0
            net=p.map.get(k,'-')
            if not k and p.fp in ('M3','M2'):
                w=h=6.7 if p.fp=='M3' else 4.7
            ref=r+'.'+k
            skip=(net=='-' or (net==G and dr) or ref in done or net in ('USB_DP','USB_DM','LX1','LX2'))
            # Layer 3 is a via-only keepout for oversized Pico stencil windows.
            if r=='U1' and k.isdigit():
                ops.append(('PAD','-',3,x-1.1,y-1.9,x+1.1,y+1.9,0,'-'))
            ops.append(('PAD',net,z,x-w/2,y-h/2,x+w/2,y+h/2,0,'-' if skip else ref))
    for n,l,w,x,y,u,v in raw:ops.append(('TRACK',n,l,x,y,u,v,w,'-'))
    order='FB GND CC1 CC2 CT3 CT4 REG_EN ENC_5V AUX_SW VBUS_5V BOOST_SW OLED_BC_VDD SCK_SRC SDI_SRC SPI_SCK SPI_TX A_RAW B_RAW ENC_A ENC_B 3V3_LOGIC SWCLK SWDIO RUN OLED_RST_N OLED_CS_N OLED_DC OLED_EN AUX_EN KEY_N SELECT_N'.split()
    for n in order:
        w={G:.25,V:.5,L:.4,S:.5,E:.45,'BOOST_SW':.5,O:.5}.get(n,.2)
        if n==S:w=.5
        ops.append(('ROUTE',n,w))
    router=os.environ.get('AFP_ROUTER',ROOT.parents[1]/'.work/router.exe')
    result=subprocess.run([str(router)],input=''.join(' '.join(map(str,t))+'\n' for t in ops),stdout=subprocess.PIPE,text=True,check=True)
    for line in result.stdout.splitlines():
        n,l,*t=line.split();raw.append((n,int(l),*map(float,t)))
    if os.getenv('REVIEW_PATH'):
        with open(os.environ['REVIEW_PATH'],'w') as f:
            for line in raw:print(*line,file=f)
    return raw

