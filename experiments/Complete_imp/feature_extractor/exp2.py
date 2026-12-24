"""feature-extractor variants, scored on held-out DS1 patients. usage: exp2.py part variant ..."""
import warnings; warnings.filterwarnings('ignore')
from sc import *; from exp_cp import fit,predict,chips,stats,jk; import torch; torch.set_num_threads(1); torch.set_flush_denormal(True)
V.update(noF5=dict(pw=None))
if __name__=='__main__':
    recs=[str(q) for q in g.DS1]; ids=np.array([int(q) for q in recs])
    for nm in sys.argv[2:]:
        f=f'{R_}/rec/X_{nm}.npz'
        if not os.path.exists(f): X,y,r=ds(recs,**V[nm]); np.savez(f,X=X,y=y,r=r)
        z=np.load(f); X,y,r=z['X'].copy(),z['y'],z['r']; c,h=ranges(X); Z=prep(X,c,h); o=[]
        for part in sys.argv[1].split(','):
            F=np.random.default_rng(int(part)).permutation(len(recs))%4; P=np.zeros((5,len(y)),int)
            for k in range(4): v=np.isin(r,ids[F==k]); n=fit(Z[~v],y[~v],k); P[0,v]=predict(n,Z[v]); P[1:,v]=chips(n,Z[v],4)
            a=np.array([[*stats(p,y),jk(p,y)*100] for p in P]); print(f'{nm:9s} part {part} | ideal [acc N S V F jk]',a[0].round(2),'| 4 chips',a[1:].mean(0).round(2),flush=True)
