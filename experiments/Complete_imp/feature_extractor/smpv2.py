"""beats for the transistor check of the retrained weights, drawn before any is simulated. usage: smpv2.py DS1|DS2 (after WTS=weights_v2 scorev2.py)
 DS1 -> smp_DS1w: the first 24 beats of the random set DS1n and 24 random ones among the 5 % with the smallest model margin
 DS2 -> smp_DS2w: same plan as sample.py: 8 random ordinary triggers per record and 110 random close ones (lowest 5 % margin with the new weights), with sampling weights"""
import sys,numpy as np; S=sys.argv[1]; R='results/'; q=np.random.default_rng(20261229); a=np.load(f'{R}all_{S}.npz'); I=np.load(f'{R}all_{S}_weights_v2.npz')['I']; s=np.sort(I,1); m=s[:,-1]-s[:,-2]; low=m<np.quantile(m,.05)
if S=='DS1':
    j=np.load(R+'smp_DS1n.npz')['id'][:24]; i=np.r_[j,q.choice(np.setdiff1d(np.where(low&(a['y']>=0))[0],j),24,False)]; w=np.ones(48)
else:
    A,W=[],[]
    for k in np.unique(a['rec']): b=np.where((a['rec']==k)&~low)[0]; n=min(8,len(b)); A.append(q.choice(b,n,False)); W.append(np.full(n,len(b)/n))
    b=np.where(low)[0]; A.append(q.choice(b,110,False)); W.append(np.full(110,len(b)/110)); i=np.concatenate(A); w=np.concatenate(W); o=q.permutation(len(i)); i,w=i[o],w[o]
np.savez(f'{R}smp_{S}w.npz',V=a['V'][i],lab=a['y'][i],id=i,w=w,low=low[i]); print(S,len(i),'beats, close',low[i].sum(),'limit %.2f uA'%np.quantile(m,.05),'classes',np.bincount(np.clip(a['y'][i],0,5)),'records',len(np.unique(a['rec'][i])))
