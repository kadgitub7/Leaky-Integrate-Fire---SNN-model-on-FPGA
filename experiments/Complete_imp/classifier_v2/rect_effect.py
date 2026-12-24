"""does the real shape of the rectifier (rounded tip, offsets; simulated curves from t_rect.py) change decisions? DS1 beats, signed F4 through the simulated curve of each corner, everything else ideal"""
import warnings; warnings.filterwarnings('ignore')
from net import *; import data; from data import *; from chip import *; from sp import RUN; from t_mc import load_net
torch.set_num_threads(1); torch.set_flush_denormal(True)
X,y,_,_,_,_=load(); n=load_net(); i=RECT[0]; m=(X[:,i]+4)/8      # |f4| in half-ranges, 0..1
sg=np.where(np.random.default_rng(0).random(len(m))<.5,-1,1)
p0=predict(n,X); print('ideal curve      ',np.round(stats(p0,y),2)); half=.15/GAIN[i]
for c in ('tt27','ss0','ff50'):
    d=np.loadtxt(f'{RUN}/rect{c}.txt'); T=d[:,0]*1e6; q=d[:,1::2]; s=(T>5)&(T<25); f=q[s,0]; xr=(q[s,2]-q[s,1])/2/.15*4
    for side in ('+','-','mixed'):
        k={'+':1,'-':-1,'mixed':sg}[side]; Z=X.copy(); Z[:,i]=np.interp(CEN[i]+k*m*half,f,xr); p=predict(n,Z); print(f'{c:5s} sign {side:5s}',np.round(stats(p,y),2),'decisions changed %.2f %%'%((p!=p0).mean()*100),'| x at zero change %.2f (ideal -4), at half range %.2f (0)'%(np.interp(CEN[i],f,xr),np.interp(CEN[i]+(1 if side!='-' else -1)*half/2,f,xr)),flush=True)
