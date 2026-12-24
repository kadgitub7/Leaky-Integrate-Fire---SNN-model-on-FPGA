"""which feature definitions? held-out DS1 patients (4 folds x partitions), chip twin of the classifier with all its errors. usage: exp1.py part name ..."""
import warnings; warnings.filterwarnings('ignore')
from ftwin import *; from exp_cp import fit,predict,chips,stats,jk; import torch; torch.set_num_threads(1); torch.set_flush_denormal(True)
C={'cache':None,'raw':dict(fhp=None),'base':{},'none':dict(pw=('none',)),
 'g25_6':dict(pw=('gamma',.025,6,0)),'g25_6_9':dict(pw=('gamma',.025,6,9)),'g20_6':dict(pw=('gamma',.020,6,0)),'g20_7_10':dict(pw=('gamma',.02,7,10)),'g30_4_6':dict(pw=('gamma',.03,4,6)),'g30_4':dict(pw=('gamma',.03,4,0)),'g30_5_8':dict(pw=('gamma',.03,5,8)),
 's25':dict(pw=('slot',.025,.131,.206)),'s12':dict(pw=('slot',.0125,.131,.206)),
 'a03':dict(alpha=.03),'a06':dict(alpha=.0625),'a12':dict(alpha=.125),'a25':dict(alpha=.25),
 't6_69':dict(t6=.069),'t6_50':dict(t6=.05),'t7_28':dict(t7a=.028),'t7_0':dict(t7a=0.),'t7_20_69':dict(t7a=.02,t6=.069)}
if __name__=='__main__':
    part=int(sys.argv[1]); recs=[str(q) for q in g.DS1]; F=np.random.default_rng(part).permutation(len(recs))%4
    for nm in sys.argv[2:]:
        if nm=='cache': z=np.load(os.path.join(VAL,'circuit_features_cache.npz')); X,y=z['X_tr'].astype(float),z['y_tr'].astype('i8'); r=np.load(os.path.join(CL,'results','beat_records.npz'))['tr']
        else: X,y,r=dataset(recs,**C[nm])
        c,h=ranges(X); Z=prep(X,c,h); P=np.zeros((5,len(y)),int); ids=np.array([int(q) for q in recs])
        for k in range(4): v=np.isin(r,ids[F==k]); n=fit(Z[~v],y[~v],k); P[0,v]=predict(n,Z[v]); P[1:,v]=chips(n,Z[v],4)
        a=np.array([[*stats(p,y),jk(p,y)*100] for p in P]); print(f'{nm:9s} part {part} n {len(y)} | ideal [acc N S V F jk]',a[0].round(2),'| 4 chips',a[1:].mean(0).round(2),flush=True)
