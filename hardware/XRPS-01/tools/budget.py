"""Screening calculations, not a forecast of any particular XR18."""
from pathlib import Path
import csv, math
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'engineering'
def write(name,cols,rows):
    with (OUT/name).open('w',newline='') as f:
        wr=csv.writer(f);wr.writerow(cols.split())
        for r in rows:wr.writerow([round(z,4) if isinstance(z,float) else z for z in r])

# Magnitudes in A, not measured load limits. A 47k resistor bleeds each P48 half.
cases={'light':[1,.2,.15,.15,0], 'mid':[2,.7,.28,.28,0], 'p48_bias':[4,2,.67,.67,.184], 'p48_step':[4,2,.67,.67,.496],
       'p48_step_loss':[4,2,.67,.67,.496], 'unequal':[3,1,.67,.12,.08],
       'screen':[4,2,.67,.67,.16], 'screen_loss':[4,2,.67,.67,.16],
       'high':[5,2.4,1,1,.16]}
rail=[]; power=[];thermal=[]
for label,amps in cases.items():
    # Efficiency at 7 V not specified. Stress case subtracts 5 percentage points.
    loss=.05 if label.endswith('_loss') else 0
    eta=[e-loss for e in [.90,.91,.89,.89,.91,.90]]
    a,b,c,d,e=amps
    rails=[5,7,15,15,48]
    useful=sum(v*i for v,i in zip(rails,amps))
    j=[a+5/4700,(b+7/4700)*7/eta[5]/12,c+15/4700,d+15/4700,e+24/47000,b+7/4700]
    v=[5,12,15,15,48,7]
    limits=[6,2.5,2,2,.625,3] # 30 W cap on both 24 V halves together
    stage=[i*u/h for i,u,h in zip(j,v,eta)]
    for k,(i,u,lim,w) in enumerate(zip(j,v,limits,stage)):
        heat=w-i*u
        rail.append([label,'U'+str(k+1),u,i,lim,lim-i,i/lim,eta[k],w,heat])
        if k<5:
            theta=15
            for ta in [35,50,60]:
                thermal.append([label,'U'+str(k+1),ta,theta,heat,ta+theta*heat,105-ta-theta*heat])
    total=sum(stage[:5]) # U6 already included in U2
    for variant,eff in [('A',.90),('A120',.895),('B1',.93),('B2',.90)]:
        split=variant=='B2'
        dc=total-stage[0] if split else total
        # A stress includes path after plug only. Adapter is specified at plug.
        # Constant-power input, 100 milliohms proposed maximum post-source loop.
        r=.10 if variant.startswith('A') else .05
        u0={'A':23.28,'A120':23.28,'B1':23.52,'B2':23.4}[variant]
        i=(u0-math.sqrt(u0*u0-4*r*dc))/(2*r)
        source=u0*i
        rating=2.5 if split else (5 if variant=='A120' else 3.75)
        wall=source/(eff-loss)+(5*j[0]/(.83-loss) if split else 0)
        inside=source-useful if variant.startswith('A') else wall-useful
        power.append([label,variant,useful,dc,i,u0-i*r,i*i*r,rating-i,source,wall,inside,wall-useful-inside,
                      'OVER' if i>rating or max(x/y for x,y in zip(j,limits))>1 else 'nominal screen only'])
write('stages.csv','scenario ref Vmag load_A rating_A spare_A utilization assumed_eff input_W loss_W',rail)
write('sources.csv','scenario option useful_W bus_load_W low_line_A bus_V path_W spare_A source24_W wall_W inside_W outside_W result',power)
write('thermal.csv','scenario ref air_C K_per_W loss_W case_C margin_to_105C',thermal)
# P48 capacitive load and discharge checks. Model two equal local capacitors,
# a lumped remote capacitor and ideal resistors. No active downstream loads.
rows=[]
for ce in [0,10,22,47,100,220]:
    for ms in [5,30,100]:
        eq=ce+4.7/2
        peak=.160+24/47000+48*eq*.001/ms
        rows.append([ce,ms,2*eq,peak,peak<=.625 and 2*eq<=180,
                     .5*eq*1e-6*48**2,94000*eq*1e-6*math.log(48/5)])
write('phantom.csv','external_uF assumed_ramp_ms equivalent_each_half_uF peak_A inside_static_limits energy_J decay_to_5V_s',rows)
assert all(x[6]>0 for x in power if x[0]=='screen')
assert any(x[-1]=='OVER' for x in power if x[0]=='high')
assert abs(5+8.4/4.22-7)<.01


# X18 p8 branch hypothesis only. Peak DEMAND if rail stayed stiff, not supply
# response. Use a 10 mA constant current sink from t=0 (conservative at low V).
# Worst instant is just after a switch. 47k switch drive current estimated as 1mA.
tab=[]
for cuf,r in [(47,390),(56.4,370.5)]:
    for step in [0,10,20,30,40,50,75,100,250]:
        conductance=1/r+1/1e5
        top=(48/r-.010)/conductance
        tau=cuf*1e-3/conductance
        def draw(ms):
            return (48-top*(1-math.exp(-ms/tau)))/r+.001
        peak=sum(draw(step*i) for i in range(16))+24/47000
        steady=16*(.011+top/1e5)+24/47000
        tab.append([cuf,r,step,tau,steady,peak,.3125-peak,.625-peak,16*cuf*1e-6*48])
write('switching.csv','C_uF R_ohm spacing_ms tau_ms steady_A requested_peak_A alt15N_spare_A U5_spare_A total_charge_at48_C',tab)
assert tab[0][5]>1.9 and tab[0][4]>.18
# Independent screens for an adjustable 24V breaker. Account for sense threshold
# tolerance at Vout=Vin, 1% shunt. This part cannot guarantee a 3.75 A ceiling.
rows=[]
for r in [10,11,12,13,15,16.2,18]:
    lo=40/(1.01*r);hi=60/(.99*r)
    rows.append([r,lo,50/r,hi,lo>3.31,hi<=3.75,r*.001*3.31**2])
write('entry.csv','Rs_mohm trip_min_A nominal_A trip_max_A supports_stress below_source_rating shunt_W',rows)
assert not any(row[4] and row[5] for row in rows)

