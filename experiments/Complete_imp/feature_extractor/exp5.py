"""does class weighting find more S and F beats? held-out DS1 patients only (4 folds x partitions), refitted circuit model, 6 simulated chips. weight of a class = (total/count)^cp; cp=0 is the adopted recipe. No DS2 file is opened (hook of train2.py).
usage: exp5.py part fold cp ... -> results/trig/e5_<cp>_<part>_<fold>.npz      exp5.py report"""
import sys; ARGS=sys.argv[1:]; sys.argv=['x']
from train2 import *; import time; sys.addaudithook(hook); torch.set_num_threads(1)
if ARGS[0]=='report':
    import glob; from net_stats import jk; o={}
    for f in glob.glob(f'{R_}/trig/e5_*.npz'): q=os.path.basename(f)[3:-4].split('_'); o.setdefault(q[0],{}).setdefault(int(q[1]),[]).append(f)
    print('pooled over the held-out folds; recall / precision in %, mean of simulated chips in brackets')
    for cp in sorted(o,key=float):
        for part,F in sorted(o[cp].items()):
            Z=[np.load(f) for f in F]; P=np.concatenate([z['P'] for z in Z],1); y=np.concatenate([z['y'] for z in Z])
            m=np.array([[ (p==y).mean()*100,jk(p,y)*100]+[v for c in range(4) for v in (100*((p==c)&(y==c)).sum()/(y==c).sum(),100*((p==c)&(y==c)).sum()/max(1,(p==c).sum()))] for p in P]); a,b=m[0],m[1:].mean(0)
            print(f'cp {cp} part {part} folds {len(F)}: acc {a[0]:.2f} ({b[0]:.2f}) j-kappa {a[1]:.1f} ({b[1]:.1f}) | '+' | '.join(f'{n} {a[2+2*i]:.1f}/{a[3+2*i]:.1f} ({b[2+2*i]:.1f}/{b[3+2*i]:.1f})' for i,n in enumerate('NSVF')))
    sys.exit()
d=np.load(f'{R_}/ds1_inputs.npz'); x,y,r=(d[q] for q in 'xyr'); ids=np.array(g.DS1).astype(int); part,k=int(ARGS[0]),int(ARGS[1]); v=np.isin(r,ids[np.random.default_rng(part).permutation(len(ids))%4==k])
for cp in ARGS[2:]:
    w=time.time(); n=fit(x[~v],y[~v],k,noise=1.3,cp=float(cp),cls=Chip2); np.savez(f'{R_}/trig/e5_{cp}_{part}_{k}.npz',P=np.r_[predict(n,x[v])[None],chips2(n,x[v],6)],y=y[v],r=r[v]); print(cp,part,k,f'{time.time()-w:.0f} s',flush=True)
