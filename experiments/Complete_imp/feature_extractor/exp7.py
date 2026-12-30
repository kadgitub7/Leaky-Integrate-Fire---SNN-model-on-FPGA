"""issue O1: can the network be trained for the larger ReRAM spread reported for SKY130 cells (about 10 uS instead of 3.87)? Held-out DS1 patients (4 folds), 10 simulated chips per spread with all other chip errors on. Training noise of the cells: 1.3 x 3.87 uS (adopted) or larger. No DS2 file is opened (hook of train2.py).
usage: exp7.py part fold noise_uS ... -> results/trig/e7_<noise>_<part>_<fold>.npz      exp7.py report"""
import sys; ARGS=sys.argv[1:]; sys.argv=['x']
from train2 import *; import time; sys.addaudithook(hook); torch.set_num_threads(1); SP=(3.87,6.,10.)
if ARGS[0]=='report':
    import glob; o={}
    for f in glob.glob(f'{R_}/trig/e7_*.npz'): q=os.path.basename(f)[3:-4].split('_'); o.setdefault(q[0],{}).setdefault(int(q[1]),[]).append(f)
    print('held-out DS1 patients; for each real spread: accuracy mean of 10 chips (worst) | recall S, V mean [range of V]')
    for nm in sorted(o,key=float):
        for part,F in sorted(o[nm].items()):
            if len(F)<4: continue
            Z=[np.load(f) for f in sorted(F)]; y=np.concatenate([z['y'] for z in Z]); s=f'trained with {nm} uS, part {part}: '
            for j,sp in enumerate(SP):
                P=np.concatenate([z['P'][j] for z in Z],1); a=np.array([[(p==y).mean()*100]+[100*((p==c)&(y==c)).sum()/(y==c).sum() for c in (1,2)] for p in P]); s+=f'at {sp} uS {a[:,0].mean():.2f} ({a[:,0].min():.2f}) S {a[:,1].mean():.0f} V {a[:,2].mean():.0f} [{a[:,2].min():.0f} to {a[:,2].max():.0f}] ; '
            print(s)
    sys.exit()
def chipsx(n,x,sig,N=10,seed=5):
    t=torch.Generator().manual_seed(seed); x=torch.tensor(x); o=[]
    for _ in range(N):
        g_=tuple(spread(q.detach(),sig,t) for q in n.conduct()); off,mi=draw(BASE,n.H,t)
        with torch.no_grad(): o.append((torch.cat([n.currents(b,g_,off) for b in x.split(6000)])*mi).argmax(1).numpy())
    return np.array(o)
d=np.load(f'{R_}/ds1_inputs.npz'); x,y,r=(d[q] for q in 'xyr'); ids=np.array(g.DS1).astype(int); part,k=int(ARGS[0]),int(ARGS[1]); v=np.isin(r,ids[np.random.default_rng(part).permutation(len(ids))%4==k])
for nm in ARGS[2:]:
    w=time.time(); n=fit(x[~v],y[~v],k,noise=float(nm)*1e-6/SIGG,cp=0.,cls=Chip2); np.savez(f'{R_}/trig/e7_{nm}_{part}_{k}.npz',P=np.array([chipsx(n,x[v],s*1e-6) for s in SP]),y=y[v]); print(nm,part,k,f'{time.time()-w:.0f} s',flush=True)
