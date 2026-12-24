"""Layer 2 as in the block diagram (differential, 650 cells) against the single positive array used here (325 cells). Held-out DS1 patients. usage: exp_diff.py single|diff partition"""
from net import *; import sys; from data import load; torch.set_num_threads(1); torch.set_flush_denormal(True)
class Diff(Chip):
    def __init__(s,seed,H=64): super().__init__(seed,H); s.w2=torch.nn.Parameter(torch.randn(H+1,5,generator=torch.Generator().manual_seed(seed+99))*.3)
    def conduct(s):
        a,b,_=super().conduct(); g=w2g(s.w2).detach()+(s.w2.abs()-s.w2.abs().detach())*GMAX; p=(s.w2>0); return a,b,torch.cat([g*p+GOFF*~p,g*~p+GOFF*p],1)     # columns 0-4 plus, 5-9 minus
    def clip(s):
        with torch.no_grad(): s.w1.clamp_(-1,1); s.w2.clamp_(-1,1)
    def currents(s,x,g=None,off=None):
        if off is not None: off=(*off[:3],torch.cat([off[3],off[3].flip(2)*-1],2))                 # each side has its own amplifier; opposite signs = independent errors adding up
        i=Chip.currents(s,x,g or s.conduct(),off); return i[:,:5]-i[:,5:]
if __name__=='__main__':
    kind,part=sys.argv[1],int(sys.argv[2]); X,y,r,_,_,_=load(); recs=np.unique(r); f=np.random.default_rng(part).permutation(len(recs))%4; P=np.zeros(len(y),int); M=[]; I=[]
    for k in range(4):
        v=np.isin(r,recs[f==k]); n=fit(X[~v],y[~v],k,cls=Diff if kind=='diff' else Chip); P[v]=predict(n,X[v]); M.append(mc(n,X[v],y[v],N=6)*[[v.sum()]+[(y[v]==c).sum() for c in range(4)]]); I.append(float(n.conduct()[2].detach().sum()*1e6))
    M=np.nansum(M,0)/[[len(y)]+[(y==c).sum() for c in range(4)]]; print(kind,'part',part,'| clean',np.round(stats(P,y),2),'| chips',np.round(M.mean(0),2),'| layer-2 conductance %.0f uS'%np.mean(I),flush=True)
