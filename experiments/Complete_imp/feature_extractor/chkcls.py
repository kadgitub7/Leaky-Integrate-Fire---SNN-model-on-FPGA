"""refitted classifier model against transistor runs it has not seen. usage: chkcls.py set ... (DS1n DS2n)"""
import sys; ARGS=sys.argv[1:]; sys.argv=['x']      # kept here: an import below changes sys.argv
from cornercls import *; from clsmodel import *; from recheck import final
n,c,h=load(); p=par(); SETS_=ARGS
for S in SETS_:
    o=final(S); q=np.argsort(o['pos']); o={k:v[q] for k,v in o.items()}; V=np.load(f'{R_}/smp_{S}.npz')['V']; H=V[:,:8]-V[:,8:9]; k=np.isfinite(o['I'][:,0]); I=o['I']*1e6; d=o['dec']; lab=o['lab']; old=cur(n,prep(H+KO+KS*(H-CK),c,h),1.)*1e6; new=cur2(n,H,p); low=np.load(f'{R_}/smp_{S}.npz'); low=low['low'] if 'low' in low.files else np.zeros(len(d),bool)
    for nm,M in (('old model',old),('refitted ',new)):
        e=(I-M)[k]; r=e-e.mean(1,keepdims=True); m=M.argmax(1); print(f'{S} {nm}: mean error',e.mean(0).round(2),'uA, rms %.2f, without common part %.2f | same class as transistors %d of %d'%(np.sqrt((e**2).mean()),np.sqrt((r**2).mean()),(m==d).sum(),len(d)),*(['(ordinary %d of %d, close %d of %d)'%((m==d)[~low].sum(),(~low).sum(),(m==d)[low].sum(),low.sum())] if low.any() else []),'| right: model',(m==lab).sum(),'transistors',(d==lab).sum(),flush=True)
