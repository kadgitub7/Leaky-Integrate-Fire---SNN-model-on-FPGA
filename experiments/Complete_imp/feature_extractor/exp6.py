"""network size and need for every feature, judged on held-out DS1 patients only (4 folds x partitions; recipe and circuit model of the adopted weights). Answers part of issue O5: these choices had been made with DS2 in view. No DS2 file is opened (hook of train2.py).
usage: exp6.py part fold name ... -> results/trig/e6_<name>_<part>_<fold>.npz      names: h32 h64 h96 h128 (hidden neurons, all features), d0 .. d7 (64 neurons, one feature held at its centre)      exp6.py report"""
import sys; ARGS=sys.argv[1:]; sys.argv=['x']
from train2 import *; import time,inspect; sys.addaudithook(hook); torch.set_num_threads(1); FN='F1 F4 F2 F5 F6 F3 F7 F8'.split()
if ARGS[0]=='report':
    import glob; from net_stats import jk; o={}
    for f in glob.glob(f'{R_}/trig/e6_*.npz'): q=os.path.basename(f)[3:-4].split('_'); o.setdefault(q[0],{}).setdefault(int(q[1]),[]).append(f)
    print('held-out DS1 patients, mean over partitions: accuracy nominal (simulated chips), j-kappa, recall of S and V; difference in accuracy to h64 per partition')
    S=lambda F:(lambda P,y:np.array([[(p==y).mean()*100,jk(p,y)*100]+[100*((p==c)&(y==c)).sum()/(y==c).sum() for c in (1,2)] for p in P]))(np.concatenate([np.load(f)['P'] for f in sorted(F)],1),np.concatenate([np.load(f)['y'] for f in sorted(F)]))
    ref={p:S(F) for p,F in o['h64'].items()}
    for n in sorted(o,key=lambda n:(n[0]!='h',int(n[1:]))):
        A={p:S(F) for p,F in o[n].items() if len(F)==4}; a=np.mean([m[0] for m in A.values()],0); b=np.mean([m[1:].mean(0) for m in A.values()],0); print(f"{n if n[0]=='h' else 'without '+FN[int(n[1:])]:12s} partitions {len(A)}: accuracy {a[0]:.2f} ({b[0]:.2f}) j-kappa {a[1]:.1f} ({b[1]:.1f}) S {a[2]:.1f} ({b[2]:.1f}) V {a[3]:.1f} ({b[3]:.1f}) | chips minus h64",[round(m[1:,0].mean()-ref[p][1:,0].mean(),2) for p,m in sorted(A.items()) if p in ref])
    sys.exit()
d=np.load(f'{R_}/ds1_inputs.npz'); x,y,r=(d[q] for q in 'xyr'); ids=np.array(g.DS1).astype(int); part,k=int(ARGS[0]),int(ARGS[1]); v=np.isin(r,ids[np.random.default_rng(part).permutation(len(ids))%4==k])
for nm in ARGS[2:]:
    w=time.time(); X=x.copy(); cls=Chip2
    if nm[0]=='d': j=int(nm[1:]); X[:,j]=np.median(x[~v][:,j])
    else: h_=int(nm[1:]); cls=lambda seed,h_=h_:Chip2(seed,h_)
    n=fit(X[~v],y[~v],k,noise=1.3,cp=0.,cls=cls); np.savez(f'{R_}/trig/e6_{nm}_{part}_{k}.npz',P=np.r_[predict(n,X[v])[None],chips2(n,X[v],6)],y=y[v],r=r[v]); print(nm,part,k,f'{time.time()-w:.0f} s',flush=True)
