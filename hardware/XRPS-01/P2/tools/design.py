"""Shared design records. Position measured in mm from lower left of survey envelope."""
import csv,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
H=ROOT/'hardware'
L=H/'libraries'
O=ROOT/'output'
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'aura-audio/XRPS-01/P2/'+s))
def save(path,s):path.write_text(s+'\n',encoding='utf-8')
sheet=uid('sheet')
C,D='RET_C','RET_D'
V,G='BUS24','BUS_RTN'
bus=['+5V','+7V','+15V','-15V','+48V']
x2=['+15V','+5V','+5V',D,C,'-15V','+48V']
x3=['+48V',C,'+15V',C,'-15V',C,'+7V','+7V',D,'+5V','+5V',D]
parts={}
def add(ref,sym,val,fp,nets,pos,sch,mpn=''):
    parts[ref]=dict(sym=sym,val=val,fp=fp,nets=nets,pos=pos,sch=sch,mpn=mpn)
# Board coordinates and A3 landscape schematic coordinates are independent.
add('J1','Feed','B2P-VH / 24V','B2P-VH',['JACK_P',G],(10,38),(39,56),'B2P-VH')
add('A1','Entry','Input protection | OPEN','Entry_port',['JACK_P',G,V],(14,61),(39,93))
for i,(mpn,p,n,xy,sc) in enumerate([
    ('THN 30-2411','RAW5',D,(98,59),(103,55)),
    ('THN 30-2412','AUX12',C,(59,59),(103,112)),
    ('THN 30-2413WI','RAWP',C,(32,20),(103,168)),
    ('THN 30-2413WI',C,'RAWN',(67,20),(103,209)),
    ('THN 30-2425WI','RAWH',C,(102,20),(103,250))],1):
    add('U'+str(i),'Dual' if i==5 else 'Single',mpn,'THN6',
        [V,G,p,'MID24' if i==5 else None,n,None],xy,sc,mpn)
add('U6','Buck','TSR 3-24150','TSR3',[None,'AUX12',C,'RAW7','SET7'],(63,39),(212,112),'TSR 3-24150')
# The supervisory and isolation functions below are requirements, not bypasses.
add('A2','GuardD','5 V cutout | OPEN','GuardD_port',['RAW5',D,'+5V'],(126,61),(295,54))
add('A3','GuardC','C cutouts | OPEN','GuardC_port',
    ['RAW7','RAWP','RAWN','RAWH',C,'+7V','+15V','-15V','+48V'],(128,28),(295,168))
add('X2','Seven','JS-4008-07 / board-in','JS-4008-07',x2,(144,25),(370,73),'JS-4008-07')
add('X3','Twelve','A2006WV-12P','A2006WV-12P',x3,(144,55),(370,173),'A2006WV-12P')
for i,(p,n,xy,sc) in enumerate([
 ('RAW5',D,(114.5,62),(168,50)),
 ('AUX12',C,(75.5,64),(158,105)),('AUX12',C,(75.5,58),(158,117)),
 ('RAWP',C,(49,25),(158,161)),('RAWP',C,(49,19),(158,173)),
 (C,'RAWN',(84,25),(158,202)),(C,'RAWN',(84,19),(158,214)),
 ('RAWH','MID24',(118.4,31),(158,243)),('MID24',C,(118.4,25),(158,255))],1):
    phantom=i>7
    add('C'+str(i),'Cap','4u7 / 50 V' if phantom else '22u / 25 V','C1210',
        [p,n],xy,sc,'C1210C475K5RACTU' if phantom else 'C1210C226M3RACTU')
for i,(p,n,xy,sc) in enumerate([
 ('RAWP',C,(39,40),(207,168)),(C,'RAWN',(82,40),(207,209)),
 ('RAWH','MID24',(98,40),(207,243)),('MID24',C,(113,40),(207,255))],1):
    add('D'+str(i),'Clamp','STPS5H100B-TR','DPAK',[None,p,n],xy,sc,'STPS5H100B-TR')
for i,(p,n,xy,sc) in enumerate([
 ('SET7',C,(54,39),(215,134)),('RAW5',D,(115,55),(220,50)),('RAW7',C,(72,38),(251,129)),
 ('RAWP',C,(50,13),(251,168)),('RAWN',C,(84,13),(251,209)),
 ('RAWH','MID24',(118.4,18),(251,243)),('MID24',C,(118.4,13),(251,255))],1):
    val,fp,mpn=('4k22  0.1%','R0805','RG2012P-4221-B-T5') if i==1 else (
        ('4k7','R1206','RC1206FR-074K7L') if i<6 else ('47k','R1206','RC1206FR-0747KL'))
    add('R'+str(i),'Res',val,fp,[p,n],xy,sc,mpn)
for i,(net,xy) in enumerate(zip([D,'+5V',C,'+7V','+15V','-15V','+48V'],
    [(123,73),(130,73),(118,46),(123,46),(128,46),(133,46),(130,8)]),1):
    add('TP'+str(i),'Probe',net,'Probe',[net],xy,(39,132+12*i))

# P2 coordinates use the same lower-left study datum as the survey.
pos={'A1':(18,58),'A2':(128,60),'A3':(125.6,25),
     'U1':(102,60),'U2':(42,60),'U3':(32,19.5),'U4':(66,19.5),'U5':(100,19.5),'U6':(67,50.54),
     'C1':(118.5,51.6),'C2':(58.5,50),'C3':(58.5,56.2),
     'C4':(48.25,9.34),'C5':(48.25,14.8),'C6':(82.25,29.66),'C7':(82.25,23.7),
     'C8':(116.2,9.34),'C9':(116.2,25.2),
     'D1':(39,37.5),'D2':(73,37.5),'D3':(104,37.5),'D4':(90,37.5),
     'R1':(74.8,51.4),'R2':(118.5,56.8),'R3':(75.65,45.3),
     'R4':(48.25,20.3),'R5':(82.25,17.7),'R6':(116.2,14.6),'R7':(116.2,30.3),
     'TP1':(124,71),'TP2':(133,71),'TP3':(124,8),'TP4':(133,40),
     'TP5':(134,34),'TP6':(134,18),'TP7':(133,11)}
for r,loc in pos.items():parts[r]['pos']=loc
def pin_table():
    with (ROOT/'pinout.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow('connector pin schematic_net physical_verified notes domain board_side mating_face observed_owner_color allocated_A pin1_evidence'.split())
        for ref,ns in [('J1',['JACK_P',G]),('X2',x2),('X3',x3),('X4',['L/N TBD','NO CONTACT','L/N TBD'])]:
            for i,net in enumerate(ns,1):
                if ref=='J1':
                    w.writerow([ref,i,net,'NO','Internal DC pigtail only','input','P2 top view 1 west','Latch north in board view. Confirm cable.','unobserved','TBD','P2 design choice'])
                    continue
                dom='primary' if ref=='X4' else ('D' if net in (D,'+5V') else 'C')
                note={'X2':'JS-4008-07 board-in. Duplicate loom only. 4=D 5=C.',
                      'X3':'A2006WV-12P. Verify actual latch and ADC mapping.',
                      'X4':'OEM only. L/N position unknown. PE separate.'}[ref]
                evidence={'X2':'Parts p27 red 1. RSD X2 red end.','X3':'p27 ADC cable red 1. Verify PSU end.','X4':'Unknown'}[ref]
                w.writerow([ref,i,net,'NO',note,dom,('TBD' if ref=='X4' else 'P2 top view 1 north'),{'X2':'Board-in. No detachable face at PSU.','X3':'P2 pin 1 right when HR face down in top view. Confirm cable.','X4':'TBD'}[ref],'unobserved','TBD',evidence])
if __name__=='__main__':pin_table()

