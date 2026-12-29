"""accuracy against the ReRAM spread, refitted classifier model, 6000 random DS1 beats, 20 chips per line with all other chip errors on (same draws in every line). Second part: cells that lose a random share of their conductance (uneven drift). usage: WTS=weights_v2 t_spread.py"""
import sys; sys.argv=['x','none']
from t_robust2 import *
from net_stats import stats as st_
def go2(sig,cell=None,N=20):
    t=torch.Generator().manual_seed(3); u=torch.Generator().manual_seed(4); a=[]
    for _ in range(N):
        G=[spread(w.detach(),1.,t) if False else torch.where(w.detach()>.5*N_.GMIN,(w.detach()+torch.randn(w.shape,generator=t)*sig).clamp(.3e-6,40e-6),w.detach()) for w in n.conduct()]; off,mi=draw(BASE,n.H,t); G=[cell(g,u) for g in G] if cell else G
        with torch.no_grad(): a.append(st_((n.currents(x0,tuple(G),off)*mi).argmax(1).numpy(),y))
    a=np.array(a); return f'accuracy mean {a[:,0].mean():.2f} sd {a[:,0].std():.2f} worst {a[:,0].min():.2f} | recall S {np.nanmean(a[:,2]):.0f} ({a[:,2].min():.0f} to {a[:,2].max():.0f}), V {a[:,3].mean():.0f} ({a[:,3].min():.0f} to {a[:,3].max():.0f})'
for s in (0,2,3.87,6,8,10,14): print(f'spread {s} uS:',go2(s*1e-6),flush=True)
for d in (.05,.1,.2,.3): print(f'every formed cell loses a random share, uniform between 0 and {2*d*100:.0f} %:',go2(3.87e-6,lambda g,t:torch.where(g>5e-7,g*(1-2*d*torch.rand(g.shape,generator=t)),g)),flush=True)
