"""fits clsmodel.py stage by stage on the probe runs of the 16 calibration beats (DS1c); the inner node voltages are the targets, not the class answers. usage: fitcls.py -> results/clsmodel.npz"""
import sys; sys.argv=['x']
from cornercls import *; import glob; from clsmodel import *; from scipy.optimize import least_squares
def probe(S):
    D=[np.load(f) for f in sorted(glob.glob(f'{R_}/probe_{S}_*.npz'))]; nm=list(D[0]['names']); P=np.concatenate([d['P'] for d in D]); v=lambda q:P[:,[nm.index(f'v({a})') for a in q]]; r=v(['vcm']); V=np.concatenate([d['V'] for d in D])
    rp,rn=v([f'rp{i}' for i in range(9)])-r,v([f'rn{i}' for i in range(9)])-r; return dict(H=V[:,:8]-V[:,8:9],x=(rp-rn)/2,rp8=rp[:,8],h=v([f'h{j}' for j in range(64)])-r,c=v([f'c{j}' for j in range(64)])-r,e=v([f'e{k}' for k in range(5)])-r,I=np.concatenate([d['I'] for d in D])*1e6,id=np.concatenate([d['id'] for d in D]))
def curve(H,x,i):      # straight part by robust fit, ends by the measured points: linear, with one bend at each end where the data need it (left-out error decides)
    u=abs(H) if i==1 else H; s=np.sort(u); lo,hi=s[0],s[-1]; best=None
    def ls(k,u_,x_): A=np.c_[np.ones(len(u_)),u_,*[np.minimum(u_-a,0) if q=='l' else np.maximum(u_-a,0) for q,a in k]]; return A
    def loo(k):
        e=[]
        for j in range(len(u)):
            m=np.arange(len(u))!=j; w=np.linalg.lstsq(ls(k,u[m],x[m]),x[m],rcond=None)[0]; e.append(x[j]-(ls(k,u[j:j+1],x[j:j+1])@w)[0])
        return np.sqrt(np.mean(np.square(e)))
    g_=np.linspace(lo,hi,41)[2:-2]; c0=[(loo([]),[])]; one=[(loo([(q,a)]),[(q,a)]) for q in 'lr' for a in g_ if ((u<a).sum()>=2 if q=='l' else (u>a).sum()>=2)]; b1=min(one,key=lambda t:t[0]); c0.append(b1)
    c0+=[(loo(b1[1]+[(q,a)]),b1[1]+[(q,a)]) for q in 'lr' for a in g_[::2] if abs(a-b1[1][0][1])>.1*(hi-lo) and ((u<a).sum()>=2 if q=='l' else (u>a).sum()>=2)]
    base=c0[0]; b=min(c0,key=lambda t:t[0]); k=base if base[0]<1.25*b[0] or base[0]<3e-4 else (b1 if b1[0]<1.25*b[0] else b); w=np.linalg.lstsq(ls(k[1],u,x),x,rcond=None)[0]; m=.02*(hi-lo)
    X=np.unique(np.r_[0 if i==1 else lo-m,[a for _,a in k[1]],hi+m]); return X,ls(k[1],X,X)@w,k,w      # beyond the covered range the curve stays constant (np.interp)
if __name__=='__main__':
    n,c,h=load(); g_=[q.detach() for q in n.conduct()]; gp,gn,g2=g_; q=probe(os.environ.get('SET','DS1c')); p=dict(b1=q['x'][:,8].mean(),b2=q['rp8'].mean()); print('beats',len(q['H']),'bias rows mV %.1f %.1f (design 150)'%(p['b1']*1e3,p['b2']*1e3)); K=[]
    for i in range(8): X,Y,k,w=curve(q['H'][:,i],q['x'][:,i],i); K.append((X,Y)); print(f"  {'F1 F4 F2 F5 F6 F3 F7 F8'.split()[i]}: slope {w[1]:.3f} (design {(2 if i==1 else 1)*.15/h[i]:.3f}), bends",[(a,round(float(v)*1e3)) for a,v in k[1]],'mV, left-out error %.2f mV'%(k[0]*1e3))
    M=max(len(a) for a,_ in K); p['kx']=np.array([np.r_[a,a[-1]+np.arange(1,M-len(a)+1)*1e-6] for a,_ in K]); p['ky']=np.array([np.r_[b,np.full(M-len(b),b[-1])] for _,b in K])
    x=torch.tensor(np.c_[q['x'][:,:8],q['x'][:,8]].astype('f4')); on=torch.tensor(q['h']>.02)
    f=lambda a:((hidden(x,gp,gn,g2,dict(A=a[0]*100,o=a[1]*1e-3))[0].numpy()-q['h'])[on.numpy()]*1e3); s=least_squares(f,[3,.3],bounds=([.2,-10],[100,10]),diff_step=.02); a=s.x; p.update(A=a[0]*100,o=a[1]*1e-3); print('neurons: rest %.2f mV rms, ideal amplifier %.2f | loop gain %.0f, offset %.2f mV'%(np.sqrt((s.fun**2).mean()),np.sqrt((f([1e4,0])**2).mean()),p['A'],a[1]))
    hh=torch.tensor(np.c_[q['h'],q['rp8']].astype('f4')); p['e']=float(q['e'].mean()); r=lin(hh,g2,p['e']).numpy()*1e6-q['I']; o=N_.lin3(hh,g2).numpy()*1e6-q['I']; print('layer 2, neuron outputs as measured, nothing fitted: rest %.2f uA rms, with the old cell %.2f'%(np.sqrt((r**2).mean()),np.sqrt((o**2).mean())))
    np.savez(f"{R_}/{os.environ.get('OUT','clsmodel'+CO_)}.npz",**p); I=cur2(n,q['H'],p); print('class currents on the calibration beats: mean error',(q['I']-I).mean(0).round(2),'rms %.2f uA'%np.sqrt(((q['I']-I)**2).mean()))
