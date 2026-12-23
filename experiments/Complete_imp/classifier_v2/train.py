"""Hardware-aware training of the 8-64-5 classifier.
Constraints built in: inputs clipped to +-4 sigma, |w|<=1 (=Gmax), one bias row per layer, layer 2 weights >=0
(argmax is unchanged if a constant is added to all classes of a hidden unit, so no negative array is needed), ReRAM spread injected.
Every choice (noise, class weighting, epochs) is made on held-out DS1 patients; DS2 is only scored by final.py."""
import sys,json,numpy as np,torch,os
from data import load,HERE
torch.set_num_threads(1)
XB=4.0; GMAX,GOFF=40.,.1; SIG=3.87/(GMAX-GOFF)
def noisy(w,s): return w if s==0 else w+torch.randn_like(w)*s*(w.abs()>.02).float()
class Net(torch.nn.Module):
    def __init__(s,seed,H=64,leak=0.05):
        super().__init__(); g=torch.Generator().manual_seed(seed)
        s.w1=torch.nn.Parameter(torch.randn(9,H,generator=g)*.35); s.w2=torch.nn.Parameter(torch.rand(H+1,5,generator=g)*.5); s.la=torch.nn.Parameter(torch.tensor(0.)); s.leak=leak
    def forward(s,x,sig=0.):
        x=torch.cat([x.clamp(-XB,XB),torch.full((len(x),1),XB)],1); z=x@noisy(s.w1,sig)
        h=torch.where(z>0,z,-s.leak*z).clamp(max=12.)           # leak: residual output of a switched-off neuron
        h=torch.cat([h,torch.full((len(x),1),6.)],1); return (h@noisy(s.w2,sig))*torch.exp(s.la)
    def clip(s):
        with torch.no_grad():
            s.w1.clamp_(-1,1); s.w2-=s.w2.min(1,keepdim=True)[0]; s.w2.clamp_(0,1)
def fit(X,y,seed,noise=1.3,cp=0.,epochs=40,lr=3e-3,bs=512,wd=0.,ls=0.):
    torch.manual_seed(seed); n=Net(seed); X=torch.tensor(X); y=torch.tensor(y); c=torch.bincount(y,minlength=5).float().clamp(min=1); cw=(c.sum()/c)**cp; cw[4]=min(cw[4],cw[3]); cw/= (cw*c).sum()/c.sum()
    o=torch.optim.Adam(n.parameters(),lr); T=epochs*(len(X)//bs); sch=torch.optim.lr_scheduler.CosineAnnealingLR(o,T)
    for e in range(epochs):
        p=torch.randperm(len(X))
        for i in range(len(X)//bs):
            j=p[i*bs:(i+1)*bs]; l=torch.nn.functional.cross_entropy(n(X[j],noise*SIG),y[j],weight=cw,label_smoothing=ls)+wd*(n.w1.abs().mean()+n.w2.abs().mean())
            o.zero_grad(); l.backward(); o.step(); sch.step(); n.clip()
    return n
def score(n,X,y,sig=0.,reps=1):
    X=torch.tensor(X); r=[]
    with torch.no_grad():
        for _ in range(reps):
            p=n(X,sig).argmax(1).numpy(); r.append([(p==y).mean()]+[(p[y==c]==c).mean() if (y==c).any() else np.nan for c in range(4)])
    return np.array(r)*100
if __name__=='__main__':   # patient-wise 4-fold validation inside DS1
    noise,cp,ep,wd=map(float,sys.argv[1:5]); X,y,r,_,_,_=load(); recs=np.unique(r); f=np.random.default_rng(0).permutation(len(recs))%4; A=[];B=[]
    for k in range(4):
        v=np.isin(r,recs[f==k]); n=fit(X[~v],y[~v],k,noise,cp,int(ep),wd=wd); A.append((v.sum(),score(n,X[v],y[v])[0])); B.append((v.sum(),score(n,X[v],y[v],SIG,10).mean(0)))
    a=lambda L:np.round([np.nansum([w*x[i] for w,x in L])/sum(w for w,x in L if not np.isnan(x[i])) for i in range(5)],2)
    print('noise %.1f cp %.2f ep %d wd %g'%(noise,cp,ep,wd),'clean [acc N S V F]',a(A),'with ReRAM spread',a(B),flush=True)
