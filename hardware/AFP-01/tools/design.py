"""AFP-01 A. Coordinates are KiCad F (rear). Dimensions in mm."""
from pathlib import Path
import csv, uuid
from urllib.parse import quote
ROOT=Path(__file__).resolve().parents[1]
H=ROOT/'hardware'
A=ROOT/'artifacts/revA'
def uid(s): return str(uuid.uuid5(uuid.NAMESPACE_URL,'afp-a/'+s))
P={}
G='GND'
V='VBUS_5V'
L='3V3_LOGIC'
S='AUX_SW'
E='ENC_5V'
O='OLED_BC_VDD'
class Part:
    def __init__(self,r,val,fp,x,y,signals,names='',mfg='',mpn='',status='BUY',numbers=None):
        self.ref,self.val,self.fp,self.x,self.y=r,val,fp,x,y
        self.nets=signals.split()
        self.names=names.split() if names else ['~']*len(self.nets)
        self.ids=numbers.split() if numbers else list(map(str,range(1,len(self.nets)+1)))
        self.mpn,self.mfg,self.status=mpn or val,mfg,status
        assert len(self.ids)==len(self.names)==len(self.nets),r
        self.uuid=uid(r)
        self.map=dict(zip(self.ids,self.nets))
        P[r]=self

Part('J1','USB4105-GF-A','USB4105',3.675,18,
     'GND VBUS_5V CC1 USB_DP USB_DM - VBUS_5V GND GND VBUS_5V CC2 USB_DP USB_DM - VBUS_5V GND GND',
     'GND VBUS CC1 D+ D- SBU1 VBUS GND GND VBUS CC2 D+ D- SBU2 VBUS GND Shell','GCT',
     numbers='A1 A4 A5 A6 A7 A8 A9 A12 B1 B4 B5 B6 B7 B8 B9 B12 SH')
for r,x,y,a,b in [('D1',11.4,18,'USB_DM','USB_DP'),('D2',11.4,10.3,'CC1','CC2')]:
    Part(r,'USBLC6-2SC6','SC6',x,y,f'{a} GND {b} {b} VBUS_5V {a}','IO1 GND IO2 IO2 VBUS IO1','ST')
pins='GP0 GP1 GND GP2 GP3 GP4 GP5 GND GP6 GP7 GP8 GP9 GND GP10 GP11 GP12 GP13 GND GP14 GP15 GP16 GP17 GND GP18 GP19 GP20 GP21 GND GP22 RUN GP26 GP27 AGND GP28 ADC_REF 3V3 3V3_EN GND VSYS VBUS SWCLK GND SWDIO GND DM DP PS LED BOOTSEL 1V1 ShellA ShellB ShellC ShellD'
pio='- - GND ENC_A ENC_B - - GND - - - - GND - - - SELECT_N GND KEY_N - OLED_DC OLED_CS_N GND SCK_SRC SDI_SRC OLED_RST_N OLED_EN GND AUX_EN RUN REG_EN - GND - - 3V3_LOGIC - GND - VBUS_5V SWCLK GND SWDIO GND USB_DM USB_DP - - - - GND GND GND GND'
Part('U1','Pico 2','Pico2',41.25,18,pio,pins,'Raspberry Pi','SC1631','OWN',' '.join(map(str,range(1,41)))+' D1 D2 D3 TP1 TP2 TP3 TP4 TP5 TP6 TP7 A B C D')
Part('U2','74LVC2G17GV','SOT457',40,35,'A_RAW GND B_RAW ENC_B 3V3_LOGIC ENC_A','1A GND 2A 2Y VCC 1Y','Nexperia','74LVC2G17GV,125','OWN')
for i,x,y,vin,en,out in [(3,85,23,S,'OLED_EN','BOOST_SW'),(4,15,36,V,'AUX_EN',S)]:
    Part('U'+str(i),'TPS22918DBVR','DBV',x,y,f'{vin} GND {en} CT{i} {out} {out}','IN GND ON CT QOD OUT','TI',status='OWN' if i==3 else 'BUY')
Part('U5','TPS63030DSKR','DSK',24,48,'ENC_5V LX2 GND LX1 AUX_SW REG_EN AUX_SW AUX_SW GND FB GND','OUT L2 PGND L1 IN EN PS VINA GND FB EP','TI')
Part('L1','1.5uH','SRP4020',19.4,48,'LX2 LX1',mfg='Bourns',mpn='SRP4020TA-1R5M')
Part('ENC1','EM14A0D-C24-L064N','EM14',32,32,'GND A_RAW - - ENC_5V B_RAW','- A SW1 SW2 + B','Bourns',status='OWN')
for i,y,net in [(1,32,'KEY_N'),(2,49,'SELECT_N')]:
    Part('SW'+str(i),'B3F-4055','B3F',165,y,f'{net} {net} GND GND','1 2 3 4','Omron',status='OWN' if i==1 else 'DNP')
Part('J2','SSW-120-01-G-S-LL','SSW20',112,12.71,'GND 3V3_LOGIC OLED_BC_VDD OLED_DC GND GND SPI_SCK SPI_TX - GND GND GND GND GND - OLED_RST_N OLED_CS_N - GND GND','VSS VDD BC_VDD DC WR RD SCLK SDIN NC DB3 DB4 DB5 DB6 DB7 NC RESET CS NC BS1 BS0','Samtec',status='OWN')
Part('JP1','OLED_5V_ENABLE','Bridge',92,20,'BOOST_SW OLED_BC_VDD',status='OPEN')
def res(i,x,y,n,m,v):
    code={'5k1':'5K10','2k2':'2K20','4k7':'4K70','33R':'33R0','100k':'100K'} 
    mpn='CRCW0603'+code[v]+'FKEA' if v in code else 'TNPW0603'+{'180k':'180K','20k':'20K0'}[v]+'BEEA'
    Part('R'+str(i),v,'R0603',x,y,n+' '+m,mfg='Vishay',mpn=mpn)
for i,(x,y,n,m,v) in enumerate([
 (11.5,4,'CC1',G,'5k1'),(11.5,6.5,'CC2',G,'5k1'),
 (81,25,'OLED_EN',G,'2k2'),(11.2,38,'AUX_EN',G,'2k2'),(28,50,'REG_EN',G,'2k2'),
 (26,45.65,E,'FB','180k'),(29.7,45.65,'FB',G,'20k'),(35,32.6,'A_RAW',G,'100k'),(35,34.5,'B_RAW',G,'100k'),
 (57.5,3.7,'SCK_SRC','SPI_SCK','33R'),(54,1.8,'SDI_SRC','SPI_TX','33R'),
 (68,3,L,'OLED_CS_N','4k7'),(74,4,'OLED_RST_N',G,'2k2'),
 (69,33,'KEY_N',L,'4k7'),(69,36,'SELECT_N',L,'4k7')],1):res(i,x,y,n,m,v)
caps={'100n':('C0603','GRM188R71H104KA93D'),'2u2':('C0805','GRM21BR71C225KA12L'),'2n2':('C0603','GRM1885C1H222JA01D'),'10u':('C1206','GRM31CR71C106KA12L')}
for i,(x,y,n,v) in enumerate([(44,35,L,'100n'),(35.8,41,E,'100n'),(31.8,41.3,E,'2u2'),
 (81,21,S,'2u2'),(89,25,'CT3','2n2'),(11,34,V,'2u2'),(19,38,'CT4','2n2'),
 (24.3,52.5,S,'10u'),(28.5,48,S,'100n'),(23,43.5,E,'10u'),(23,40.7,E,'10u'),
 (91,9,L,'100n'),(89.5,16.5,L,'2u2'),(94.5,16.5,O,'2u2')],1):
    fp,mpn=caps[v]
    Part('C'+str(i),v,fp,x,y,n+' GND',mfg='Murata',mpn=mpn)
for i,(n,x,y) in enumerate([(V,12,27),(G,8,26),(L,32,3),(S,12,44),(E,33,45),(G,36,45),(O,98,20),
 ('A_RAW',28,35),('B_RAW',38.5,40.5),('ENC_A',44,31.5),('ENC_B',46,38),('SPI_SCK',103,9),
 ('SPI_TX',106,6.5),('RUN',46,3),('SWCLK',75,21.54),(G,75,19),('SWDIO',75,16.46),('BOOST_SW',89,20)],1):
    Part('TP'+str(i),n,'Probe',x,y,n,status='PCB')
mounts=[(5,5),(175,5),(175,59),(5,59),(77,59),(5,31)]
oled_holes=[(x,y) for y in (13.21,51.21) for x in (70.4,153.6)]
for i,(x,y) in enumerate(mounts+oled_holes,1):
    Part('H'+str(i),'M3' if i<=len(mounts) else 'M2','M3' if i<=len(mounts) else 'M2',x,y,'',status='PCB')
def bom():
    purchase={'J1':'https://www.digikey.com/en/products/detail/gct/USB4105-GF-A/11198441','U4':'https://www.ti.com/product/TPS22918/part-details/TPS22918DBVR','U5':'https://www.ti.com/product/TPS63030/part-details/TPS63030DSKR','D1':'https://www.st.com/en/protections-and-emi-filters/usblc6-2.html','L1':'https://www.bourns.com/docs/Product-Datasheets/srp4020ta.pdf'}
    catalog={'CRCW06035K10FKEA':1174748,'CRCW06032K20FKEA':1174704,'CRCW06034K70FKEA':1174744,
             'CRCW0603100KFKEA':1180038,'CRCW060333R0FKEA':1179638,'TNPW0603180KBEEA':7354956,
             'TNPW060320K0BEEA':1857070,'GRM1885C1H222JA01D':586951,'GRM188R71H104KA93D':587143,
             'GRM31CR71C106KA12L':5027610,'GRM21BR71C225KA12L':965948,'SRP4020TA-1R5M':4901003,
             'TPS63030DSKR':1972182,'TPS22918DBVR':5994601,'USBLC6-2SC6':1040559,'B3F-4055':31799}
    supplier={'Vishay':'vishay-dale','Murata':'murata-electronics','TI':'texas-instruments',
              'Bourns':'bourns-inc','ST':'stmicroelectronics','Omron':'aratas-formerly-omron-components'}
    groups={}
    for p in P.values():
        groups.setdefault((p.status,p.mfg,p.mpn,p.val,p.fp),[]).append(p.ref)
    rows=[]
    for (st,m,mpn,v,f),refs in groups.items():
        link=purchase.get(refs[0],'https://www.digikey.com/en/products/result?keywords='+quote(mpn) if m else '')
        if mpn in catalog:link=f"https://www.digikey.com/en/products/detail/{supplier[m]}/{mpn}/{catalog[mpn]}"
        rows.append([' '.join(refs),len(refs),st,m,mpn,v,f,link])
    rows+= [['DISP1',1,'OWN','Newhaven','NHD-3.12-25664UCW2','option 1 only','off-board','https://newhavendisplay.com/content/specs/NHD-3.12-25664UCW2.pdf'],
    ['J2M',1,'OWN','Samtec','TSW-120-07-G-S','on DISP1','off-board','https://www.samtec.com/products/tsw-120-07-g-s'],
    ['KNOB1',1,'INSPECT','unknown','TBD','50 mm nominal','shaft',''],
    ['KNOB1_ALT',1,'OPTION','Kilo','OESL-90-3-5','31.75 skirt','shaft','https://www.digikey.com/en/products/detail/kilo-international/OESL-90-3-5/710773']]
    for name in ['bom','bom-delta']:
        with open(H/(name+'.csv'),'w',newline='') as f:
            w=csv.writer(f)
            w.writerow(['refs','qty_per_board','state','manufacturer','MPN','value','package','source_or_distributor_lookup'])
            w.writerows(r for r in rows if name=='bom' or r[2] in ('BUY','OPTION','DNP'))
if __name__=='__main__':bom()

