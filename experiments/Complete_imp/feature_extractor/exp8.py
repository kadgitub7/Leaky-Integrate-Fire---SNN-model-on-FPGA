"""the same network and training on other feature sets: the eight features a DS1-only search picks (all candidates / only those known at the time of the decision), against the eight of the circuit (e6_h64). Candidates are ideal software values, scaled with DS1 training patients to the input range; the circuit's features carry the circuit's errors.
usage: exp8.py part fold set ... (set: all | causal) -> results/trig/e8_<set>_<part>_<fold>.npz     exp8.py report"""
import sys; ARGS=sys.argv[1:]; sys.argv=['x']
from train2 import *; import time; sys.addaudithook(hook); torch.set_num_threads(1)
if ARGS[0]=='report':
    import glob; o={}
    for f in glob.glob(f'{R_}/trig/e8_*.npz')+glob.glob(f'{R_}/trig/e6_h64_*.npz'): q=os.path.basename(f)[3:-4].split('_'); o.setdefault(q[0],{}).setdefault(int(q[1]),[]).append(f)
    for n in o:
        A=[]
        for p,F in o[n].items():
            if len(F)<4: continue
            P=np.concatenate([np.load(f)['P'] for f in sorted(F)],1); y=np.concatenate([np.load(f)['y'] for f in sorted(F)]); m=np.array([[(q==y).mean()*100]+[100*((q==c)&(y==c)).sum()/(y==c).sum() for c in (1,2,3)] for q in P]); A.append(np.r_[m[0],m[1:].mean(0)])
        if A: a=np.mean(A,0); print(f'{dict(h64="circuit",all="DS1 search, all candidates",causal="DS1 search, known at the decision").get(n,n)}: partitions {len(A)} accuracy {a[0]:.2f} (simulated chips {a[4]:.2f}) recall S {a[1]:.1f} V {a[2]:.1f} F {a[3]:.1f} | per partition',[round(q[4],2) for q in A])
    sys.exit()
z=np.load(f'{R_}/cand_DS1.npz'); y,r=z['y'],z['r']; ids=np.array(g.DS1).astype(int); part,k=int(ARGS[0]),int(ARGS[1]); v=np.isin(r,ids[np.random.default_rng(part).permutation(len(ids))%4==k])
for nm in ARGS[2:]:
    w=time.time(); q=np.load(f'{R_}/sel_ds1'+('_causal' if nm=='causal' else '')+'.npz'); N_=q['names'].tolist(); X=np.nan_to_num(z['x'][:,[N_.index(a) for a in q['sel'].tolist()]]).astype('f4'); lo,hi=np.percentile(X[~v],[.5,99.5],axis=0); X=((X-(lo+hi)/2)/(hi-lo)*.3).clip(-.15,.15).astype('f4')
    n=fit(X[~v],y[~v],k,noise=1.3,cp=0.,cls=Chip2); np.savez(f'{R_}/trig/e8_{nm}_{part}_{k}.npz',P=np.r_[predict(n,X[v])[None],chips2(n,X[v],6)],y=y[v],r=r[v]); print(nm,part,k,f'{time.time()-w:.0f} s',flush=True)
