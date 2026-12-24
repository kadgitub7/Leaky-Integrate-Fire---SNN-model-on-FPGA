"""frozen weights when the R-peak trigger is late or jitters (DS1; the features are recomputed from the ECG at the moved trigger). usage: t_timing.py i"""
import warnings; warnings.filterwarnings('ignore')
from exp_cp import *; from t_mc import load_net; from data import prep; import generate_circuit_feature_cache as g
C=[('on time',0,0),('2.8 ms late',1,0),('5.6 ms late',2,0),('8.3 ms late',3,0),('random, sd 2.8 ms',0,1),('random, sd 5.6 ms',0,2)]; n=load_net(); W=g.wfdb.rdann
for nm,lag,sd in C[int(sys.argv[1])::3]:
    r=np.random.default_rng(0)
    def f(*a,**k):
        q=W(*a,**k); q.sample=q.sample+lag+np.round(r.normal(0,sd,len(q.sample))).astype(int); return q
    g.wfdb.rdann=f; o=g.extract_circuit_matched_features(g.DS1,g.DATA); X,y=(lambda a,b:(a,b.astype("i8")) if a.ndim==2 else (b,a.astype("i8")))(*map(np.asarray,o[:2])); p=predict(n,prep(X)); print(f'{nm:20s} beats {len(y)} [acc N S V F]',np.round(stats(p,y),2),flush=True)
