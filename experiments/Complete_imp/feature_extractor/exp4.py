"""held-out DS1 patients (4 folds): weights trained with the old circuit model against weights trained with the refitted one, both scored with the refitted one. No DS2 file is opened.
usage: exp4.py cache | exp4.py part fold option ...     option: old (net.py, as frozen weights were made) or training noise for the refitted model, e.g. 1.3 -> results/trig/e4_<option>_<part>_<fold>.npz"""
import sys; ARGS=sys.argv[1:]; sys.argv=['x']
from train2 import *; import time
F_=f'{R_}/ds1_inputs.npz'
if __name__=='__main__':
    if ARGS[0]=='cache': X,y,r=feat(g.DS1); c,h=iface(); np.savez(F_,x=inp(X),Z=prep(X,c,h),y=y,r=r); sys.exit()
    d=np.load(F_); x,Z,y,r=(d[q] for q in ('x','Z','y','r')); ids=np.array(g.DS1).astype(int); part,k=int(ARGS[0]),int(ARGS[1]); v=np.isin(r,ids[np.random.default_rng(part).permutation(len(ids))%4==k])
    for o in ARGS[2:]:
        w=time.time(); n=as2(fit(Z[~v],y[~v],k)) if o=='old' else fit(x[~v],y[~v],k,noise=float(o),cls=Chip2); a=time.time()-w; P=np.r_[predict(n,x[v])[None],chips2(n,x[v],10)]; np.savez(f'{R_}/trig/e4_{o}_{part}_{k}.npz',P=P,y=y[v],r=r[v],G=float((n.conduct()[0]+n.conduct()[1]).sum())*1e6)
        print(o,part,k,np.round(stats(P[0],y[v]),2),'chips',np.round(np.nanmean([stats(p,y[v]) for p in P[1:]],0),2),f'fit {a:.0f} s, total {time.time()-w:.0f} s',flush=True)
