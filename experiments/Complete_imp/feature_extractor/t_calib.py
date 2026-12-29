"""calibration per chip, simulated: M test inputs (DS1 feature voltages) are applied, the five class currents are measured after their copy and compared with the design values; only the five bias cells of layer 2 are reprogrammed (0.1 to 40 uS, new programming error drawn). Scored on 6000 other DS1 beats, 20 chips, same draws in every line.
usage: WTS=weights_v2 t_calib.py spread_uS M ..."""
import sys; CAL_=sys.argv[1:]; sys.argv=['x','none']
from t_robust2 import *; from net_stats import stats as st_
SG_=float(CAL_[0])*1e-6; g0=[w.detach() for w in n.conduct()]; b2=float(P_['b2']); d=np.load(f'{R_}/ds1_inputs.npz'); q=np.random.default_rng(11); T=torch.tensor(d['x'][q.permutation(len(d['y']))[:256]]); NOM=n.currents(T).detach()
def pr(g,t): return torch.where(g>.5*N_.GMIN,(g+torch.randn(g.shape,generator=t)*SG_).clamp(.3e-6,40e-6),g)
print('output bias cells as trained, uS',(g0[2][64]*1e6).numpy().round(1),flush=True); L=[]
for M in [0]+list(map(int,CAL_[1:])):
    t=torch.Generator().manual_seed(3); a=[]; E0=[]; E1=[]
    for s in range(20):
        G=[pr(w,t) for w in g0]; off,mi=draw(BASE,n.H,t); u=torch.Generator().manual_seed(50+s); G=[w.clone() for w in G]
        with torch.no_grad():
            f=lambda x:n.currents(x,tuple(G),off)*mi
            e=(f(T)-NOM).mean(0); E0.append((e-e.mean()).numpy()*1e6)
            if M:
                for _ in range(2):      # measure, reprogram, measure again, correct once more
                    m=(f(T[:M])-NOM[:M]).mean(0); want=G[2][64]-m/b2; lo,hi=.1e-6,40e-6; c=torch.linspace(-60e-6,60e-6,241); w=(want[None]+c[:,None]); k=((w-w.clamp(lo,hi))**2).sum(1)+1e-3*(w-20e-6).pow(2).sum(1); g=w[k.argmin()].clamp(lo,hi); G[2][64]=pr(torch.where(g<.5*N_.GMIN,torch.full_like(g,N_.GOFF),g),u)
            e=(f(T)-NOM).mean(0); E1.append((e-e.mean()).numpy()*1e6); a.append(st_(f(x0).argmax(1).numpy(),y))
    a=np.array(a); print(f'spread {CAL_[0]} uS, '+(f'{M} test inputs' if M else 'not calibrated')+f': accuracy mean {a[:,0].mean():.2f} sd {a[:,0].std():.2f} worst {a[:,0].min():.2f} | recall S {a[:,2].mean():.0f} ({a[:,2].min():.0f} to {a[:,2].max():.0f}), V {a[:,3].mean():.0f} ({a[:,3].min():.0f} to {a[:,3].max():.0f}) | mean error of the class currents {np.sqrt(np.mean(np.square(E1))):.2f} uA rms',flush=True)
