"""Shared design records. Position measured in mm from lower left of survey envelope."""
import csv,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
H=ROOT/'hardware'
L=H/'libraries'
O=ROOT/'output'
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'aura-audio/XRPS-01/P1/'+s))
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
add('J1','Feed','24 V DC only','Input_hold',['JACK_P',G],(11,38),(39,56))
add('A1','Entry','Input protection | OPEN','Entry_hold',['JACK_P',G,V],(14,61),(39,93))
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
add('A2','GuardD','5 V cutout | OPEN','GuardD_hold',['RAW5',D,'+5V'],(126,61),(295,54))
add('A3','GuardC','C cutouts | OPEN','GuardC_hold',
    ['RAW7','RAWP','RAWN','RAWH',C,'+7V','+15V','-15V','+48V'],(128,28),(295,168))
add('X2','Seven','3.96 mm | verify','Seven_hold',x2,(141,25),(370,73))
add('X3','Twelve','2.00 mm | verify','Twelve_hold',x3,(141,55),(370,173))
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

def pin_table():
    with (ROOT/'pinout.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow('connector pin schematic_net physical_verified notes domain board_side mating_face observed_owner_color allocated_A pin1_evidence'.split())
        for ref,ns in [('X2',x2),('X3',x3),('X4',['L/N TBD','NO CONTACT','L/N TBD'])]:
            for i,net in enumerate(ns,1):
                dom='primary' if ref=='X4' else ('D' if net in (D,'+5V') else 'C')
                note={'X2':'Board-in possible. DO NOT CUT. Verify pin 4 = D and 5 = C.',
                      'X3':'Check contact ordering, key and return continuity at ADC.',
                      'X4':'OEM only. L/N position unknown. PE separate.'}[ref]
                evidence={'X2':'Parts p27 red 1. RSD X2 red end.','X3':'p27 ADC cable red 1. Verify PSU end.','X4':'Unknown'}[ref]
                w.writerow([ref,i,net,'NO',note,dom,'TBD','TBD','unobserved','TBD',evidence])
if __name__=='__main__':pin_table()

