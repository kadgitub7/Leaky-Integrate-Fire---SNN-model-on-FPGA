"""what the dip of the shared follower costs: the P-wave sampler steps every 23.5 ms, free running; if it steps shortly before FIRE, the stored R amplitude of lead 1 is too low by A*level*exp(-u/tau), u = time since the step (uniform). F8 gets the error of this beat, F3 this one minus the last one. Frozen weights, refitted model. usage: t_dipscore.py DS1|DS2 [A tau_ms]"""
import os,sys; ar=sys.argv[1:]; os.environ.pop('TRIG',None); sys.argv=['x']; os.environ['WTS']='weights_v2'
from cornercls import *; from clsmodel import *; from exp3 import missed
A,tau=(float(ar[1]),float(ar[2])*1e-3) if len(ar)>2 else (.26,1.2e-3); p=par(); n=load()[0]; rec=getattr(g,ar[0]); X,y,r=feat(rec); m=missed(rec); LV=X[:,7]; per=23.5e-3
def sc(X):
    H=(X+KS*CK-KO)/(1+KS); C=np.concatenate([cur2(n,x,p) for x in np.array_split(H[y>=0],40)]).argmax(1); Y=np.r_[y[y>=0],m]; P=np.r_[C,np.full(len(m),9)]; return C,[100*(P==Y).mean()]+[100*(P[Y==c]==c).mean() for c in range(4)]+[100*(Y[P==c]==c).mean() for c in range(1,4)]
C0,a=sc(X); print(ar[0],'without dip   acc %.2f | recall N S V F %.1f %.1f %.1f %.1f | precision S V F %.1f %.1f %.1f'%tuple(a),flush=True)
for s in range(3):
    u=np.random.default_rng(s).random(len(X))*per; D=A*LV*np.exp(-u/tau); Z=X.copy(); Z[:,7]-=D; Z[:,5]-=D; Z[1:,5]+=D[:-1]; C,a=sc(Z); hit=abs(D[y>=0])>5e-3
    print(ar[0],f'with dip, seed {s}: beats with more than 5 mV {100*hit.mean():.1f} %% | acc %.2f | recall %.1f %.1f %.1f %.1f | precision %.1f %.1f %.1f'%tuple(a),'| decisions changed %.2f %%'%(100*(C!=C0).mean()),flush=True)
