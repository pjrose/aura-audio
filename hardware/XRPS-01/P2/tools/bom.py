"""P2 parts used in routing plus connector candidates. No procurement release."""
from design import *
source=ROOT.parent/'engineering/BOM.csv'
rows={}
for row in csv.DictReader(source.open(encoding='utf-8-sig')):
    if 'A' in row['options'].split():rows[row['MPN']]=row
with (ROOT/'BOM.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f)
    w.writerow('refs qty manufacturer MPN DigiKey_US source status'.split())
    for mpn in dict.fromkeys(v['mpn'] for v in parts.values() if v['mpn'] and v['mpn'] in rows):
        p=rows[mpn]
        refs=[r for r,v in parts.items() if v['mpn']==mpn]
        w.writerow([' '.join(refs),len(refs),p['manufacturer'],mpn,p['DigiKey_US'],p['url'],p['preliminary_only']])
    def jst(r,n,m,s,url,notes):
        w.writerow([r,n,'JST',m,'455-'+s+'-ND','https://www.digikey.com/en/products/detail/jst-sales-america-inc/'+url,notes])
    jst('J1',1,'B2P-VH','1639','B2P-VH/926547','Vertical DC input. No mains')
    jst('J1-housing',1,'VHR-2N','VHR-2N','VHR-2N/608624','Keyed pigtail')
    jst('J1-contact',2,'SVH-21T-P1.1','1133CT','SVH-21T-P1-1/527368','Crimp, 18-22 AWG. Verify insulation, tooling and cut-tape MOQ')
    for m,r in [('54-00064','Panel'),('GST90A24-P1M','Adapter')]:
        p=rows[m];w.writerow([r,1,p['manufacturer'],m,p['DigiKey_US'],p['url'],'Off board. '+p['preliminary_only']])
    oem='https://www.musictribeparts.com/pdf/behringer/XR18.pdf'
    w.writerow(['X2-assembly',1,'Behringer','Q81-00000-98176','',oem+'#page=27','Preferred whole service loom if obtainable. X2 rows below describe this assembly, do not double count'])
    for r,n,m,doc,descr in [
       ('X2',1,'JS-4008-07','B0396','W71-47107-06760 board-in housing. No generic header'),
       ('X2-board-contact',7,'JS-4008-TP','B0396','Candidate only. Confirm against OEM JS-4008-T, R84-19056-06015'),
       ('X2-main',1,'JS-1121-07','A0396','Mates to main JS1120-07. Confirm housing code and locking'),
       ('X2-main-contact',7,'JS-1121-T','A0396','Candidate only. Verify 18 AWG conductor, plating, OD and die')]:
        w.writerow([r,n,'Chyao Shiunn',m,'','https://www.chyaoshiunn.com.tw/files/'+doc+'_01_D.pdf',descr])
    w.writerow(['X2-wire',7,'TBD','UL1007 18 AWG','','','OEM loom 150 mm nominal. Confirm length reference and continuity'])
    w.writerow(['X3',1,'Joint Tech','A2006WV-12P','','https://www.lcsc.com/product-detail/wire-to-board-connector_hr-joint-tech-elec-a2006wv-12p_C465373.html','W71-23112-04751. C465373 sourcing exception. Verify key, stock and revision'])
    w.writerow(['X3-loom',1,'Behringer','Q81-00000-04037','',oem+'#page=27','Candidate ADC cable only. Preserve original. Exact mate and current open'])
    w.writerow(['A1 A2 A3','','','','','','Open test interfaces. Protection circuits missing. Do not jumper'])
    w.writerow(['TP1 TP2 TP3 TP4 TP5 TP6 TP7','','','','','','Copper probes only'])
    w.writerow(['System','','','','','','Filtering, retention, panel, harnesses, thermal solution and mounting open'])
