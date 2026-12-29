"""what the chip tolerates, with the refitted classifier model (repeat of classifier_v2/t_robust.py): 6000 random DS1 beats, every normal chip error also on, 12 chips per line, the same draws in every line. usage: WTS=weights_v2 t_robust2.py cells|features"""
import sys; ARGS=sys.argv[1:]; sys.argv=['x']
from train2 import *; GOFF=N_.GOFF
n=as2(load()[0]); c,h=iface(); V=np.load(f'{R_}/all_DS1.npz'); ok=np.where(V['y']>=0)[0]; j=ok[np.random.default_rng(0).permutation(len(ok))[:6000]]; H=V['V'][j,:8]-V['V'][j,8:9]; y=V['y'][j]; x0=torch.tensor(K.rows(H,P_).astype('f4')); U=lambda g,t:torch.rand(g.shape,generator=t)
def go(cell=None,feat=None,N=12):
    t=torch.Generator().manual_seed(3); u=torch.Generator().manual_seed(4); q=np.random.default_rng(4); a=[]
    for _ in range(N):
        G=[spread(w.detach(),SIGG,t) for w in n.conduct()]; off,mi=draw(BASE,n.H,t); G=[cell(g,u) for g in G] if cell else G; x=torch.tensor(K.rows(feat(H,q),P_).astype('f4')) if feat else x0
        with torch.no_grad(): a.append(((n.currents(x,tuple(G),off)*mi).argmax(1).numpy()==y).mean()*100)
    return f'mean {np.mean(a):.2f} worst {np.min(a):.2f}'
if ARGS[0]!='none': print('weights',os.environ.get('WTS','weights'),'| as designed:',go(),flush=True)
if ARGS[0]=='cells':
    for p in (.001,.005,.01,.025): print(f'{p*100:.1f} % of cells stuck open (0.1 uS):',go(lambda g,t:torch.where(U(g,t)<p,torch.full_like(g,GOFF),g)),'| stuck on (40 uS, end of the measured cell range):',go(lambda g,t:torch.where(U(g,t)<p,torch.full_like(g,40e-6),g)),flush=True)
    for p in (.1,.2,.3): print(f'all formed cells lose {p*100:.0f} %:',go(lambda g,t:torch.where(g>5e-7,g*(1-p),g)),flush=True)
elif ARGS[0]=='features':
    for m in (2,5,10): print(f'error of {m} % of the range on every feature: random per beat',go(None,lambda H,q:H+q.normal(size=H.shape)*2*h*m/100),'| fixed offset per chip',go(None,lambda H,q:H+q.normal(size=8)*2*h*m/100),'| gain error',go(None,lambda H,q:H*(1+q.normal(size=8)*m/100)),flush=True)
