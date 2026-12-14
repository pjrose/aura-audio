"""Screen 5 V copper. Sheet mesh with equipotential plated rims. Excludes all contact, barrel and protection loss."""
from copper import *
import csv
import numpy as np
from scipy.sparse import coo_matrix,csgraph
from scipy.sparse.linalg import spsolve
def solve(k,step,source,sinks):
    terms={n:(x,y,r) for n,(z,x,y,r) in barrels.items() if z==k}
    ids={n:i for i,n in enumerate(terms)}
    N=len(ids);i=[];j=[];g=[]
    for l in layers:
        a=shapes.get((k,l))
        if a is None:continue
        sh.prepare(a)
        x,y,u,v=a.bounds
        X,Y=np.meshgrid(np.arange(x-step,u+step,step),np.arange(y-step,v+step,step))
        good=sh.contains_xy(a,X,Y)
        grid=np.full(X.shape,-1,int)
        for n,(px,py,r) in terms.items():
            # Collapse the drilled disk and nearest ring of copper to a single node across layers.
            grid[good&((X-px)**2+(Y-py)**2<=(r+step*.5)**2)]=ids[n]
        free=good&(grid<0);n=free.sum()
        grid[free]=np.arange(N,N+n);N+=n
        for p,q in ((grid[:-1],grid[1:]),(grid[:,:-1],grid[:,1:])):
            ok=(p>=0)&(q>=0)&(p!=q)
            i.extend(p[ok]);j.extend(q[ok]);g.extend(np.full(ok.sum(),thick[l]*1000/17.24))
    A=coo_matrix((g,(i,j)),(N,N)).tocsr()
    A=A+A.T
    labels=csgraph.connected_components(A,directed=False)[1]
    ref=ids[source]
    idx=np.flatnonzero(labels==labels[ref]);idx=idx[idx!=ref]
    L=csgraph.laplacian(A).tocsc()[idx,:][:,idx]
    # One amp in each isolated test, one column per load contact.
    test=np.zeros((N,len(sinks)))
    for n,contact in enumerate(sinks):
        assert labels[ids[contact]]==labels[ref],contact
        test[ids[contact],n]=1
    V=spsolve(L,test[idx])
    return np.diag(test[idx].T@V.reshape(len(idx),-1))
with (dst/'checks/5V.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow('mesh_mm sink return raw_mohm feed_mohm return_mohm loop_mohm_20C drop_mV_4A_20C drop_mV_4A_80C'.split())
    for step in (.20,.125):
        c=solve('RAW5',step,'U1.3',['A2.1'])[0]
        sinks=['X2.2','X2.3','X3.10','X3.11']
        returns=['X2.4','X3.9','X3.12']
        plus=solve('+5V',step,'A2.3',sinks)
        minus=solve('RET_D',step,'U1.5',returns)
        for x,a in zip(sinks,plus):
            for y,v in zip(returns,minus):
                if x[:2]!=y[:2]:continue
                r=c+a+v
                z=[step,x,y]+[round(t,3) for t in (c,a,v,r,4*r,4*r*(1+.00393*60))]
                w.writerow(z);print(*z)
