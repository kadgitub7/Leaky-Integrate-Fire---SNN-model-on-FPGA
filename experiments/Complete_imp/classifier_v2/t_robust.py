"""What the trained chip tolerates (DS1 sample, twin, every normal chip-to-chip error also on; 12 chips per line). usage: t_robust.py cells | features"""
from exp_cp import *; from t_mc import load_net
def go(n,X,y,cell=None,feat=None,N=12):
    t=torch.Generator().manual_seed(3); a=[]
    for _ in range(N):
        G=[spread(q.detach(),SIGG,t) for q in n.conduct()]; off,mi=draw(BASE,n.H,t); Z=torch.tensor(X)
        if cell: G=[cell(g,t) for g in G]
        if feat: Z=feat(Z,t).clamp(-4,4)
        with torch.no_grad(): a.append((( n.currents(Z,tuple(G),off)*mi).argmax(1).numpy()==y).mean()*100)
    return f'mean {np.mean(a):.2f} worst {np.min(a):.2f}'
X,y=load()[:2]; j=np.random.default_rng(0).permutation(len(X))[:6000]; X,y=X[j],y[j]; n=load_net(); U=lambda g,t:torch.rand(g.shape,generator=t)
if __name__=='__main__':
    print('as designed:',go(n,X,y),flush=True)
    if sys.argv[1]=='cells':
        for p in (.001,.005,.01,.025): print(f'{p*100:.1f} % of cells stuck open (0.1 uS):',go(n,X,y,lambda g,t:torch.where(U(g,t)<p,torch.full_like(g,GOFF),g)),'| stuck on (60 uS):',go(n,X,y,lambda g,t:torch.where(U(g,t)<p,torch.full_like(g,60e-6),g)),flush=True)
        for p in (.1,.2,.3): print(f'all formed cells lose {p*100:.0f} %:',go(n,X,y,lambda g,t:torch.where(g>5e-7,g*(1-p),g)),flush=True)
    else:
        nm='F1 F4 F2 F5 F6 F3 F7 F8'.split(); e=lambda k:torch.eye(8)[k] if k is not None else torch.ones(8)
        for m in (2,5,10,20):   # percent of the feature's full range (150 mV half range -> 8 units)
            print(f'error of {m} % of the range on every feature: random per beat',go(n,X,y,None,lambda Z,t:Z+torch.randn(Z.shape,generator=t)*8*m/100),'| fixed offset per chip',go(n,X,y,None,lambda Z,t:Z+torch.randn(8,generator=t)*8*m/100),'| gain error (of value)',go(n,X,y,None,lambda Z,t:Z*(1+torch.randn(8,generator=t)*m/100)),flush=True)
        for k in range(8): print(f'{nm[k]} alone, 10 % of range: random per beat',go(n,X,y,None,lambda Z,t:Z+torch.randn(Z.shape,generator=t)*.8*e(k),N=6),'| fixed offset',go(n,X,y,None,lambda Z,t:Z+torch.randn(8,generator=t)*.8*e(k),N=12),flush=True)
