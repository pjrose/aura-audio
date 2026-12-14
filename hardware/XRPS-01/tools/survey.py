"""Reconstruct two distinct XR18 patterns. All outputs are estimates, never drill data."""
from pathlib import Path
import csv, json
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'mechanical'
# Raw embedded bitmaps, NOT screen coordinates or the service PDF page size.
# Page 45. Intercepts of y +/- x/sqrt(3) at top face of PCB.
edges=np.array([2089.1,2600.,407.5,135.])
pcb=np.array([[1482.7,1248.2],[1894.9,1486.0],[2104.3,1365.2]])
feet=np.array([[1555.1,1488.9],[1761.9,1607.9],[2141.6,1546.8]])
# Page 46. Centers of the four pierced lugs of the detached assembly, flipped by
# 180 degrees from the rear view. Never mix with the projected chassis bosses.
lugs=np.array([[1243.5,889.5],[959.5,864.5],[1445.5,1135.5],[772.,1166.5]])
# Original 2561x1184 RSD JPG. Solder ring centers in PCB plane, not screw crowns.
rings=np.array([[1132.5,926],[1608,948],[841.5,533],[1892.5,438.5]])
# LL, LR, UR, UL. First row = extended PCB edges. Next four = module tops.
pixels=np.array([[[758,943],[1988,997],[1944,377],[837,332]],
 [[1163,443],[1505,456],[1507,299],[1173,286]],
 [[1146,613],[1506,624],[1505,462],[1158,451]],
 [[1139,832],[1505,846],[1505,667],[1149,654]],
 [[1510,896],[1726,902],[1722,769],[1508,761]]])
sizes=np.array([[52.4,27.2,24],[52.5,27.4,23],[52.4,27.2,24],[31.75,20.32,10.4]])
x2=[[1907,716],[1923,875]]
x3=[[1883,495.5],[1891,628.5]]
def iso45(a=edges,p=pcb,f=feet,scale=3508/840):
    # Inferred half-scale despite A3 1:1 title. Isometric projection of 1 mm has horizontal component 1/sqrt(2).
    b=np.array([[1,1],[1,-1]])/np.sqrt(2)
    b[1]/=np.sqrt(3)
    b*=scale
    off=np.array([[1/np.sqrt(3),1],[1/np.sqrt(3),-1]])
    origin=np.linalg.solve(off,[a[0],-a[2]])
    wh=np.array([a[1]-a[0],a[2]-a[3]])/(2*b[1,0])
    return wh,(p-origin)@np.linalg.inv(b).T,(f-f[0])@np.linalg.inv(b).T

def rear46(a=.0875,b=.006,c=1.56,l=lugs,scale=3508/840):
    # A3 1:2, observed directions of chassis width, height and depth.
    # Orthographic camera rows must be orthogonal and unit length.
    r=np.array([[1,b,1],[a,1,-c]])
    weights=np.linalg.solve(np.stack((r[0]**2,r[1]**2,r[0]*r[1])),[1,1,0])
    m=r*np.sqrt(weights)*scale
    xy=(l[0]-l)@np.linalg.inv(m[:,:2]).T
    xy[:,1]*=-1  # +Y upward in board view, native raster +v downward before rotation
    return xy,np.linalg.norm(m,axis=0)*[0,114.3,38.1]

def homography(p,corners=pixels[0]):
    # Solve inverse homography from the extended perimeter to the unit square.
    A=[]; z=[]
    for (x,y),(u,v) in zip(corners,[(0,0),(1,0),(1,1),(0,1)]):
        A.extend([[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]])
        z.extend([u,v])
    m=np.r_[np.linalg.solve(A,z),1].reshape(3,3)
    q=np.c_[p,np.ones(len(p))]@m.T
    return q[:,:2]/q[:,2:]

def spare(size):
    # Klinkers 480x640 image, rotated 90 degrees CCW with no resampling.
    # Fitted edge intersections and approximate dark-center centroids.
    k=np.array([[95,274],[451,277],[437.75,114.2],[115,102.25]])
    p=np.array([[110.4,262.9],[438.55,266.7],[427.1,122.3],[125.7,111.3]])
    xy=homography(p,k)*size
    # Pixel areas of 4-connected dark region containing the center of each
    # 11 px square, PIL luminance below 75, 85 and 95 respectively.
    areas=np.array([[46,50,53],[30,35,42],[29,33,34],[43,48,52]])
    d=[]
    for pt,a in zip(p,areas):
        u=homography(pt+np.array([[0,0],[1,0],[0,1]]),k)*size
        d.append(np.sqrt(a*abs(np.linalg.det(u[1:]-u[0]))*4/np.pi))
    return xy,np.array(d)

def camera():
    # Independent check only. Fit a pinhole camera, mild radial term and unknown
    # principal point, with four free module positions. Ignore chassis and pitches.
    def model(w):
        wh=w[:2]; loc=w[2:10].reshape(-1,2)
        t=w[10:13]; r=Rotation.from_rotvec(w[13:16]).as_matrix()
        f=w[16]; o=w[17:19]; k=w[19]
        def project(a):
            v=a@r.T+t
            v=v[:,:2]/v[:,2:]
            return f*v*(1+k*np.sum(v*v,axis=1)[:,None])+o
        def unproject(a):
            v=(a-o)/f
            for i in range(5):v=(a-o)/f/(1+k*np.sum(v*v,axis=1)[:,None])
            v=np.c_[v,np.ones(len(a))]@r
            d=t@r
            return (v*(d[2]/v[:,2:])-d)[:,:2]
        residual=[]
        for i,(b,(x,y,z)) in enumerate(zip(np.vstack(([0,0],loc)),np.vstack((np.r_[wh,0],sizes)))):
            p=np.array([[0,0],[x,0],[x,y],[0,y]])+b
            residual.extend(((project(np.c_[p,np.full(4,z)])-pixels[i])/2).ravel())
        residual.extend((o-[1280,592])/400)
        residual.append(k/.15)
        return np.array(residual),unproject(rings)
    w0=[180,100,55,72,55,45,55,13,110,11,-78,53,320,2.7,.065,-.02,2200,1280,592,0]
    sol=least_squares(lambda w:model(w)[0],w0)
    assert sol.success
    err,p=model(sol.x)
    return sol.x[:2],p-p[0],np.sqrt(np.mean((err[:40]*2)**2))

def solve(corners=pixels[0],markers=rings,offsets=None):
    if offsets is None:offsets=rear46()[0]
    u=homography(markers,corners)
    # Calibrate only B.x and D.y. Reserve C and D.x for validation.
    wh=[offsets[1,0]/(u[1,0]-u[0,0]),offsets[3,1]/(u[3,1]-u[0,1])]
    return np.array(wh),u*wh

def simulation(n=3000):
    rng=np.random.default_rng(1801)
    def shake(a,sigma):return rng.normal(a,sigma)
    out=[]
    for _ in range(n):
        scale=3508/840*shake(1,.003)
        a,p,f=iso45(shake(edges,1.2),shake(pcb,1),shake(feet,1),scale)
        q,_=rear46(*shake([.0875,.006,1.56],[.001,.002,.02]),shake(lugs,.9),scale)
        w,j=solve(shake(pixels[0],2),shake(rings,[[1,1],[1,1],[3,2],[2,1.5]]),q)
        out.append(np.vstack((a,p,q,w,j)))
    return np.percentile(out,[2.5,97.5],axis=0)

def calc():
    size,op,tab=iso45()
    off,label=rear46()
    wh,rp=solve()
    model_size,md,rms=camera()
    low,high=simulation()
    check,dark=spare(size)
    hidden=op[0]+op[2]-op[1]
    points={'OEM':(size,np.vstack((op,hidden))),'RSD':(wh,rp)}
    with (OUT/'photo_estimates.csv').open('w',newline='') as stream:
        csvout=csv.writer(stream)
        csvout.writerow(['frame','feature','x_mm','y_mm','x_p025','x_p975','y_p025','y_p975','basis','physical_verified'])
        for idx,(frame,(d,pts)) in enumerate(points.items()):
            for i,xy in enumerate(np.vstack((d,pts))):
                row=idx*8+i
                key=['envelope_WH','A','B','C','D'][i]
                desc=('p45 outline','p45 visible','p45 visible','p45 visible','hidden - parallelogram hypothesis only')[i] if idx==0 else ('photo + p46' if i<3 else 'partly occluded ring')
                bounds=[] if idx==0 and i==4 else [low[row,0],high[row,0],low[row,1],high[row,1]]
                csvout.writerow([frame,key,*[f'{v:.2f}' for v in xy],*([f'{v:.2f}' for v in bounds] or ['']*4),desc,'NO'])
        for i,xy in enumerate(off):
            j=4+i
            csvout.writerow(['chassis_from_A','ABCD'[i],*[f'{v:.2f}' for v in [*xy,low[j,0],high[j,0],low[j,1],high[j,1]]],'p46 tabs','NO'])
    def rounded(a):return np.round(a,3).tolist()
    report={'status':'ESTIMATES ONLY - NOT FOR FABRICATION',
        'spare_centers_mm_scaled_to_p45':rounded(check),
        'spare_offsets_from_A_mm':rounded(check-check[0]),
        'spare_dark_area_equiv_diameter_mm_at_75_85_95':rounded(dark),
        'p45_tab_offsets_mm_A_B_D':rounded(tab),'p46_offsets_mm_A_B_C_D':rounded(off),
        'p46_label_predicted_px_long_short':rounded(label[1:]),
        'RSD_photo_minus_p46_offsets_mm':rounded(rp-rp[0]-off),
        'RSD_held_out_pitch_spans_mm_assuming_plane':{n:rounded(np.linalg.norm(np.diff(homography(x)*wh,axis=0))) for n,x in [('X2',x2),('X3',x3)]},
        'module_only_WH_mm':rounded(model_size),'module_only_offsets_mm':rounded(md),
        'module_only_rms_px':rounded(rms)}
    (OUT/'residuals.json').write_text(json.dumps(report,indent=2)+'\n')
    assert np.max(abs(tab-off[[0,1,3]]))<1
    assert np.max(abs(rp-rp[0]-off))<1.25
    return points,report
if __name__=='__main__':print(calc())


