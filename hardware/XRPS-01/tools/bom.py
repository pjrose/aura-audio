"""DigiKey US screening ledger. Indexed price at qty 1, no procurement authority."""
from design import ROOT,parts,csv
from decimal import Decimal
lines="""A|Adapter|MEAN WELL|GST90A24-P1M|1866-2157-ND|30.80|2142|17|mean-well-usa-inc/GST90A24-P1M/7703720|Indexed stock conflicts. C13 cord separate. PE review
A|J1|Tensility|54-00064|839-54-00064-ND|2.74|1852|18|tensility/54-00064/6206245|Panel jack only. Lead interface and panel on hold
A|A1|Analog Devices|LTC4368IMS-2#PBF|505-LTC4368IMS-2#PBF-ND|8.05|54|23|analog-devices-inc/LTC4368IMS-2-PBF/6820038|Controller candidate only. FETs and entire circuit open
A B1|U1|Traco Power|THN 30-2411|1951-2305-ND|78.45|358|19|traco-power/THN-30-2411/9383340|5 V 6 A isolated D. Thermal risk
A B1 B2|U2|Traco Power|THN 30-2412|1951-2307-ND|78.45|658|18|traco-power/THN-30-2412/9383342|12 V 2.5 A isolated C
A B1 B2|U3 U4|Traco Power|THN 30-2413WI|1951-1708-ND|81.32|435|19|traco-power/THN-30-2413WI/9382745|Two separate single 15 V 2 A modules
ALT|U5-alt|Traco Power|THN 15-2425N|1951-3287-ND|43.15|53|19|traco-power/THN-15-2425N/9829279|Balanced 24 V halves. Confirm series use
A B1 B2|U6|Traco Power|TSR 3-24150|1951-1320-ND|33.93|394|18|traco-power/TSR-3-24150/9382353|Adjustable 3 A. Verify trim and filter
A B1 B2|D1 D2 D3 D4|STMicroelectronics|STPS5H100B-TR|497-6587-1-ND|1.20|16631|15|stmicroelectronics/STPS5H100B-TR/1865309|100 V 5 A provisional reverse shunts. Verify energy
A B1|C1|KEMET|C1210C226M3RACTU|399-C1210C226M3RACTUCT-ND|2.71|14714|18|kemet/C1210C226M3RACTU/3317484|22 uF 25 V X7R 1210 20 percent
A B1 B2|C2 C3 C4 C5 C6 C7|KEMET|C1210C226M3RACTU|399-C1210C226M3RACTUCT-ND|2.71|14714|18|kemet/C1210C226M3RACTU/3317484|22 uF 25 V X7R 1210 20 percent. Ripple test baseline
A B1 B2|C8 C9|KEMET|C1210C475K5RACTU|399-C1210C475K5RACTUCT-ND|0.95|96401|23|kemet/C1210C475K5RACTU/3095476|4.7 uF 50 V X7R 1210 10 percent
A B1 B2|R1|Susumu|RG2012P-4221-B-T5|RG20P4.22KBCT-ND|0.12|6766|18|susumu/RG2012P-4221-B-T5/1240763|4.22 kohm 0.1 percent 0805 check trim
A B1 B2|R2 R3 R4 R5|Yageo|RC1206FR-074K7L|311-4.70KFRCT-ND|0.11|167514|17|yageo/RC1206FR-074K7L/728887|4.7 kohm 1 percent 1206
A B1 B2|R6 R7|Yageo|RC1206FR-0747KL|311-47.0KFRCT-ND|0.11|180152|22|yageo/RC1206FR-0747KL/731878|47 kohm 1 percent 1206
B1|AC1|MEAN WELL|IRM-90-24|1866-IRM-90-24-ND|23.60|4504|17|mean-well-usa-inc/IRM-90-24/11562716|Alternative AC front end only
B2|AC2|MEAN WELL|IRM-30-5|1866-3051-ND|12.90|429|17|mean-well-usa-inc/IRM-30-5/7704672|Split AC digital
B2|AC3|MEAN WELL|IRM-60-24|1866-3067-ND|15.40|6250|17|mean-well-usa-inc/IRM-60-24/7704690|Split AC analog bus
ALT|Adapter120|MEAN WELL|GST120A24-P1M|1866-2040-ND|44.70|4331|17|mean-well-usa-inc/GST120A24-P1M/7703595|AC FG tied to negative. Different grounding. Stock conflicts
ALT|A2-study|Texas Instruments|TPS259824LNRGER|296-53588-1-ND|4.28|2924|16|texas-instruments/TPS259824LNRGER/10273230|Low drop only. Requires independent tight OVP and reverse protection
ALT|A3-7-study|Texas Instruments|TPS259474LRPWR|296-TPS259474LRPWRCT-ND|1.95|39855|20|texas-instruments/TPS259474LRPWR/14124057|7 V breaker candidate only. Verify drop and thresholds
ALT|U1-HS|Traco Power|THN-HS1|1951-1360-ND|5.84|847|19|traco-power/THN-HS1/9382393|Thermal sensitivity only. Not fitted
A B1 B2|U5|Traco Power|THN 30-2425WI|THN30-2425WI-ND|87.05|60|19|traco-power/THN-30-2425WI/9345018|Balanced 625 mA halves. Series startup open
ALT|U34-alt|Traco Power|THN 30-2423|1951-1709-ND|81.22|204|18|traco-power/THN-30-2423/9382746|Dual 15 V. Cross regulation risk"""
total={k:Decimal(0) for k in ['A','B1','B2']}
seen=set()
with (ROOT/'engineering/BOM.csv').open('w',newline='') as f:
    wr=csv.writer(f)
    wr.writerow('options refs count manufacturer MPN DigiKey_US unit_USD ext_USD indexed_stock standard_lead_wk url preliminary_only'.split())
    for row in lines.splitlines():
        opts,refs,mfr,mpn,sku,price,stock,lead,path,note=row.split('|')
        qty=len(refs.split())
        cost=qty*Decimal(price)
        for o in opts.split():
            if o!='ALT':total[o]+=cost
        if 'A' in opts.split():
            for ref in refs.split():
                assert ref not in seen
                seen.add(ref)
                if ref not in ('Adapter','J1','A1'):assert mpn==parts[ref]['mpn']
        wr.writerow([opts,refs,qty,mfr,mpn,sku,price,cost,stock,lead,'https://www.digikey.com/en/products/detail/'+path,note])
    for ref,msg in [('A2','D cutoff and monitor'),('A3','C multirail guard and discharge'),
        ('X2','7 way loom or reversible adapter'),('X3','A2006WV-12P candidate. No approved DigiKey mate'),
        ('system','PCB insulation mechanics fusing filters harnesses control and cooling TBD'),
        ('TP1 TP2 TP3 TP4 TP5 TP6 TP7','Bare probe pads only')]:
        seen.update(ref.split())
        wr.writerow(['A B1 B2',ref,'','','','','','','','','',msg])
assert set(parts)<=seen
print('Priced items only in USD',total)
