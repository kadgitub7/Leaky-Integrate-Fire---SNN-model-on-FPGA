"""what the classifier model does with inputs outside the range of its 16 calibration beats: constant ends (clsmodel.py as frozen, the headline figure) against straight continuation of the last segment (sensitivity only).
usage: WTS=... t_ends.py DS1|DS2 [transistor set]"""
import sys,os; TA=sys.argv[1:]; os.environ.pop('TRIG',None); sys.argv=['x']
from cornercls import *; from clsmodel import *
def ends(p):
    X,Y=[],[]
    for i in range(8):
        x,k=np.unique(p['kx'][i],return_index=True); y=p['ky'][i][k]; m=np.r_[True,np.diff(x)>1e-4]; x,y=x[m],y[m]; lo=-1e-3 if i==1 else -.6
        X.append(np.r_[lo,x,.6]); Y.append(np.r_[y[0]+(y[1]-y[0])/(x[1]-x[0])*(lo-x[0]),y,y[-1]+(y[-1]-y[-2])/(x[-1]-x[-2])*(.6-x[-1])])
    M=max(map(len,X)); q=dict(p); q['kx']=np.array([np.r_[v,v[-1]+np.arange(1,M-len(v)+1)*1e-6] for v in X]); q['ky']=np.array([np.r_[v,np.full(M-len(v),v[-1])] for v in Y]); return q
def outside(H,p): return np.stack([((abs(H[:,i]) if i==1 else H[:,i])<p['kx'][i][0])|((abs(H[:,i]) if i==1 else H[:,i])>p['kx'][i][-1]+1e-5) for i in range(8)],1)
if __name__=='__main__':
    n,c,h=load(); p=par(); q=ends(p); a=np.load(f'{R_}/all_{TA[0]}.npz'); y=a['y']; ok=y>=0; H=a['V'][:,:8]-a['V'][:,8:9]; o=outside(H,p); f=lambda P:np.concatenate([cur2(n,x,P) for x in np.array_split(H,40)]).argmax(1); A,B=f(p),f(q); w=o.any(1)
    print(TA[0],os.environ.get('WTS','weights'),'beats with an input outside the calibrated range %.2f %%, per channel F1 F4 F2 F5 F6 F3 F7 F8'%(w.mean()*100),(o.mean(0)*100).round(2)); print('  decisions changed by straight continuation',(A!=B).sum(),'of',len(A),'| triggered beats right: constant ends %.2f %%, straight %.2f %% | beats outside only: %.2f, %.2f'%tuple(100*(d==y)[s].mean() for s in (ok,ok&w) for d in (A,B)))
    if len(TA)>1:
        os.environ['TRIG']='first'; from recheck import final
        r=final(TA[1]); k=np.argsort(r['pos']); r={u:v[k] for u,v in r.items()}; V=np.load(f'{R_}/smp_{TA[1]}.npz')['V']; H=V[:,:8]-V[:,8:9]; w=outside(H,p).any(1); I=r['I']*1e6
        for t,P in (('constant ends',p),('straight',q)): e=I-cur2(n,H,P); s=e-e.mean(1,keepdims=True); m=lambda z,b:np.sqrt((z[b]**2).mean()); print(f'  {TA[1]} {t}: current error uA rms inside {m(e,~w):.2f} (without common part {m(s,~w):.2f}, {(~w).sum()} beats), outside {m(e,w):.2f} ({m(s,w):.2f}, {w.sum()} beats)')
