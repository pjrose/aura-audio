"""Read exported XML, CAM and drill files independently of the synthesis code."""
from pathlib import Path
from collections import Counter
from xml.etree import ElementTree as ET
import re, csv, io
from gerbonara import GerberFile,ExcellonFile
import resvg_py
from PIL import Image
root=Path(__file__).resolve().parents[1]
a=root/'artifacts/revA'; fab=a/'fab'; out=a/'copper-and-plane-review'
nets={(n.get('ref'),n.get('pin')):net.get('name').lstrip('/') for net in ET.parse(a/'checks/net.xml').findall('nets/net') for n in net.findall('node')}
def verify(r,want,ids=None):
    for id,expected in zip(ids or range(1,len(want.split())+1),want.split(),strict=True):
        actual=nets[r,str(id)]
        assert (actual.startswith('unconnected-') if expected=='x' else expected==actual),(r,id,expected,actual)
    print(r,'drawing cross-check',len(want.split()),'pins')
verify('J2','GND 3V3_LOGIC OLED_BC_VDD OLED_DC GND GND SPI_SCK SPI_TX x GND GND GND GND GND x OLED_RST_N OLED_CS_N x GND GND')
verify('J1','GND VBUS_5V CC1 USB_DP USB_DM x VBUS_5V GND GND VBUS_5V CC2 USB_DP USB_DM x VBUS_5V GND GND',
       'A1 A4 A5 A6 A7 A8 A9 A12 B1 B4 B5 B6 B7 B8 B9 B12 SH'.split())
verify('U1','x x GND ENC_A ENC_B x x GND x x x x GND x x x SELECT_N GND KEY_N x OLED_DC OLED_CS_N GND SCK_SRC SDI_SRC OLED_RST_N OLED_EN GND AUX_EN RUN REG_EN x GND x x 3V3_LOGIC x GND x VBUS_5V')
verify('U1','GND USB_DM USB_DP x x x x SWCLK GND SWDIO GND GND GND GND','TP1 TP2 TP3 TP4 TP5 TP6 TP7 D1 D2 D3 A B C D'.split())
verify('ENC1','GND A_RAW x x ENC_5V B_RAW')
verify('U2','A_RAW GND B_RAW ENC_B 3V3_LOGIC ENC_A')
verify('U3','AUX_SW GND OLED_EN CT3 BOOST_SW BOOST_SW')
verify('U4','VBUS_5V GND AUX_EN CT4 AUX_SW AUX_SW')
verify('U5','ENC_5V LX2 GND LX1 AUX_SW REG_EN AUX_SW AUX_SW GND FB GND')
verify('L1','LX2 LX1');verify('JP1','BOOST_SW OLED_BC_VDD')
verify('SW1','KEY_N KEY_N GND GND');verify('SW2','SELECT_N SELECT_N GND GND')
verify('D1','USB_DM GND USB_DP USB_DP VBUS_5V USB_DM')
verify('D2','CC1 GND CC2 CC2 VBUS_5V CC1')
for i,net in enumerate('CC1 CC2 OLED_EN AUX_EN REG_EN'.split(),1):verify('R'+str(i),net+' GND')
for i,pins in enumerate(["ENC_5V FB","FB GND","A_RAW GND","B_RAW GND","SCK_SRC SPI_SCK",
                         "SDI_SRC SPI_TX","3V3_LOGIC OLED_CS_N","OLED_RST_N GND",
                         "KEY_N 3V3_LOGIC","SELECT_N 3V3_LOGIC"],6):verify("R"+str(i),pins)
for i,rail in enumerate("3V3_LOGIC ENC_5V ENC_5V AUX_SW CT3 VBUS_5V CT4 AUX_SW AUX_SW ENC_5V ENC_5V 3V3_LOGIC 3V3_LOGIC OLED_BC_VDD".split(),1):
    verify('C'+str(i),rail+' GND')
for i,n in enumerate("VBUS_5V GND 3V3_LOGIC AUX_SW ENC_5V GND OLED_BC_VDD A_RAW B_RAW ENC_A ENC_B SPI_SCK SPI_TX RUN SWCLK GND SWDIO BOOST_SW".split(),1):
    verify('TP'+str(i),n)
assert len(nets)==226
print(len(nets),'netlist nodes')
img={}
def raster(layer,name,pol):
    svg=str(layer.to_svg(force_bounds=((40,-124),(220,-60)),bg='black',fg='white'))
    svg=svg.replace('180mm','4500').replace('64mm','1600')
    im=Image.open(io.BytesIO(resvg_py.svg_to_bytes(svg_string=svg,width=4500,height=1600,background='#000000'))).convert('L')
    im.save(out/(name+'.png'))
    img[name]=im
    print(name,pol,len(layer.objects),'primitives')
for f in sorted(fab.glob('*.gbr')):
    name=f.stem[7:]
    pol='Profile' if name=='Edge_Cuts' else re.search('FilePolarity,([A-Za-z]+)',f.read_text()).group(1)
    assert (pol=='Profile') or pol==('Negative' if name.endswith('Mask') else 'Positive')
    layer=GerberFile.open(f);raster(layer,name,pol)
    if name=='F_Paste':paste=layer.objects
assert len(img)==10
for suffix,total in [('PTH',176),('NPTH',16)]:
    drill=ExcellonFile.open(fab/('AFP-01-'+suffix+'.drl'))
    assert len(drill.objects)==total
    print('tool diameters',Counter(round(o.tool.diameter,2) for o in drill.objects))
    raster(drill,suffix,'drill')
    if suffix=='PTH':
        assert sum(type(o).__name__=='Line' for o in drill.objects)==4
        for o in drill.objects:
            if round(o.tool.diameter,2)==.30:
                x,y=round((o.x-40)*25),round((-o.y-60)*25)
                assert img['F_Paste'].crop((x-4,y-4,x+5,y+5)).getbbox() is None,('wick risk',o)
def feature(x,y,pasted=True):
    for key in ('F_Cu','F_Mask','F_Paste'):
        lit=img[key].getpixel((round(25*x),round(25*y)))>127
        assert lit==(key!='F_Paste' or pasted),(x,y,key,lit)
for x,y in [(16.95,17),(16.95,19),(20.25,18),(17.25,15.275),(17.25,20.725),(20.28,15.575),(20.28,20.425),(24,48)]:
    feature(x,y)
for x in [91.3,92.7]:feature(x,20,False)
for y in [8.31,27.69]:
    for i in range(20):
        x=17.12+2.54*i
        feature(x,y)
        box=next(o.bounding_box() for o in paste if abs(o.x-40-x)<1e-4 and abs(o.y+60+y)<1e-4)
        assert round(box[1][0]-box[0][0],2)==2.2 and round(box[1][1]-box[0][1],2)==3.8
print('40 stencil apertures, TP1-3, shell, EP, no jumper paste or via drill in paste')
for key in ('In1_Cu','In2_Cu'):
    bw=img[key].point(lambda v:255 if v>127 else 0)
    percent=bw.histogram()[255]*100/(bw.width*bw.height)
    print(key,'projected copper before drilling %.2f%%'%percent)
    assert percent>95
    for i in range(7355,16951,10):
        x=i/1000
        half=.75+max(0,min(.2,x-8.6))-max(0,min(.725,x-13.85))+max(0,min(.775,x-15.25))
        for side in [-1,1]:
            for edge in [-.125,0,.125]:
                y=18+side*half+edge
                assert bw.getpixel((round(x*25),round(25*y)))!=0,(key,x,y)
for name,im in img.items():
    if name in ('F_Cu','F_Mask','F_Paste','In1_Cu'):
        im.crop((0,6*25,690,30*25)).save(out/('USB-'+name+'.png'))
print('USB nominal return samples solid on both planes')
# All surface mount components enter on F.
assert not (fab/'AFP-01-B_Paste.gbr').exists()
smd={row['Ref'] for row in csv.DictReader((a/'assembly/smd.csv').open())}
assert {'U1','U5','J1','D2'}<=smd and not {'SW1','SW2','JP1'}&smd
print('SMT',len(smd),'placements')
