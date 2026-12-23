"""Behavioural twin of the chip, differentiable, in volts and amps, with the same elements as the netlist.
Used for hardware-aware training and for all-beat / Monte Carlo scoring; its agreement with ngspice is measured in t_full.py."""
import numpy as np,torch
XB=4.; KX=.15/XB; HB=.15; GMAX,GMIN,GOFF=40e-6,1e-6,.1e-6; RF=20e3; SIGG=3.87e-6   # sigma: worst relaxation spread measured on a 130 nm HfOx array (NeuRRAM)
VR=.43; RON=1.62e3
def cell(v,g):      # 1T1R programmed to small-signal conductance g: sinh device in series with its access transistor (one Newton step is enough at these currents)
    i=g*v; vd=v-i*RON; g0=g/(1-g*RON); return i+(g0*VR*torch.sinh(vd/VR)-i)/(1+g0*RON)
def w2g(w): a=w.abs(); return torch.where(a*GMAX<.5*GMIN,torch.full_like(w,GOFF),(a*GMAX).clamp(GMIN,GMAX))   # unused polarity and near-zero cells stay unformed (<0.1 uS in the PDK data)
class Ste(torch.autograd.Function):
    @staticmethod
    def forward(c,w): return w2g(w)
    @staticmethod
    def backward(c,g): return g*GMAX
def spread(g,s,gen=None): return g if s==0 else torch.where(g>.5*GMIN,(g+torch.randn(g.shape,generator=gen)*s).clamp(min=.3e-6),g)
class Chip(torch.nn.Module):
    def __init__(s,seed,H=64):
        super().__init__(); g=torch.Generator().manual_seed(seed); s.H=H
        s.w1=torch.nn.Parameter(torch.randn(9,H,generator=g)*.35); s.w2=torch.nn.Parameter(torch.rand(H+1,5,generator=g)*.5); s.la=torch.nn.Parameter(torch.tensor(2.))
    def conduct(s): a1=Ste.apply(s.w1) if False else s.w1; g=w2g(s.w1).detach()+(s.w1.abs()-s.w1.abs().detach())*GMAX; g2=w2g(s.w2).detach()+(s.w2-s.w2.detach())*GMAX; return g*(s.w1>0)+GOFF*(s.w1<=0),g*(s.w1<=0)+GOFF*(s.w1>0),g2
    def currents(s,x,g=None,off=None,rows=False):
        gp,gn,g2=g or s.conduct(); vo,vr,rf,ro=off or (0.,0.,1.,0.)      # neuron offsets [V], row errors [V] (2,9), Rf ratio, layer-2 column offsets [V]
        x=torch.cat([x.clamp(-XB,XB),torch.full((len(x),1),XB)],1)*KX; vp,vn=(x,-x) if isinstance(vr,float) else (x+vr[0],-x+vr[1])
        I=sum((cell(v[:,:,None]-(vo if isinstance(vo,float) else vo),G[None])).sum(1) for v,G in ((vp,gp),(vn,gn)))
        gc=(gp+gn).sum(0); gr=g2[:-1].sum(1); leak=1/gr/(1/gr+RF+1/gc)/(gc*RF)
        h=torch.where(I>0,I,-leak*I)*RF*rf+(vo if not isinstance(vo,float) else 0.); h=h.clamp(max=.75)
        h=torch.cat([h,torch.full((len(x),1),HB)],1)
        return cell(h[:,:,None]-ro,g2[None]).sum(1)
    def forward(s,x,sig=0.):
        g=s.conduct(); g=tuple(spread(a,sig) for a in g) if sig else g
        return s.currents(x,g)*1e6*torch.exp(s.la-3)
    def clip(s):
        with torch.no_grad(): s.w1.clamp_(-1,1); s.w2-=s.w2.min(1,keepdim=True)[0]; s.w2.clamp_(0,1)
def fit(X,y,seed,noise=1.3,cp=.25,epochs=30,lr=3e-3,bs=512,log=False):
    torch.manual_seed(seed); n=Chip(seed); X=torch.tensor(X); y=torch.tensor(y); c=torch.bincount(y,minlength=5).float().clamp(min=1); cw=(c.sum()/c)**cp; cw[4]=min(cw[4],cw[3]); cw/=(cw*c).sum()/c.sum()
    o=torch.optim.Adam(n.parameters(),lr); T=epochs*(len(X)//bs); sch=torch.optim.lr_scheduler.CosineAnnealingLR(o,T)
    for e in range(epochs):
        p=torch.randperm(len(X)); L=0
        for i in range(len(X)//bs):
            j=p[i*bs:(i+1)*bs]; l=torch.nn.functional.cross_entropy(n(X[j],noise*SIGG),y[j],weight=cw); o.zero_grad(); l.backward(); o.step(); sch.step(); n.clip(); L+=l.item()
        if log: print(e,round(L/(len(X)//bs),4),flush=True)
    return n
def predict(n,X,**k):
    with torch.no_grad(): return torch.cat([n.currents(torch.tensor(b),**k).argmax(1) for b in np.array_split(X,12)]).numpy()
def stats(p,y): return np.array([(p==y).mean()]+[(p[y==c]==c).mean() if (y==c).any() else np.nan for c in range(4)])*100
if __name__=='__main__':
    import sys; from data import load; torch.set_num_threads(2); k=int(sys.argv[1]); X,y,r,_,_,_=load(); recs=np.unique(r); f=np.random.default_rng(0).permutation(len(recs))%4; v=np.isin(r,recs[f==k]); n=fit(X[~v],y[~v],k)
    g=torch.Generator().manual_seed(1); a=stats(predict(n,X[v]),y[v]); b=np.mean([stats(predict(n,X[v],g=tuple(spread(q,SIGG,g) for q in n.conduct())),y[v]) for _ in range(8)],0)
    print(k,v.sum(),'clean',np.round(a,2),'spread',np.round(b,2),flush=True)
