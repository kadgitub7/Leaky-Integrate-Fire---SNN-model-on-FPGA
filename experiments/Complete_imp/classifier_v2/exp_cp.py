"""class weighting: accuracy and j-kappa (the index used for inter-patient ECG work, see README) on held-out DS1 patients, averaged over simulated chips. usage: exp_cp.py cp partition"""
from net import *; import sys,warnings; warnings.filterwarnings('ignore'); from data import load; torch.set_num_threads(1); torch.set_flush_denormal(True)
def jk(p,y):   # Mar et al. 2011: kappa/2 + (Se_S + Se_V + P_S + P_V)/8, classes N S V F
    k=y<4; p,y=p[k],y[k]; C=np.array([[((y==a)&(p==b)).sum() for b in range(4)] for a in range(4)],float); n=C.sum(); po=np.trace(C)/n; pe=(C.sum(0)*C.sum(1)).sum()/n**2
    se=lambda c:C[c,c]/max(C[c].sum(),1); pp=lambda c:C[c,c]/max(C[:,c].sum(),1); return .5*(po-pe)/(1-pe)+(se(1)+se(2)+pp(1)+pp(2))/8
def chips(n,X,N,seed=5):
    t=torch.Generator().manual_seed(seed); X=torch.tensor(X); o=[]
    for _ in range(N):
        g=tuple(spread(q.detach(),SIGG,t) for q in n.conduct()); off,mi=draw(BASE,n.H,t)
        with torch.no_grad(): o.append((torch.cat([n.currents(b,g,off) for b in X.split(6000)])*mi).argmax(1).numpy())
    return np.array(o)
if __name__=='__main__':
    cp,part=float(sys.argv[1]),int(sys.argv[2]); X,y,r,_,_,_=load(); recs=np.unique(r); f=np.random.default_rng(part).permutation(len(recs))%4; P=np.zeros((9,len(y)),int)
    for k in range(4): v=np.isin(r,recs[f==k]); n=fit(X[~v],y[~v],k,cp=cp); P[0,v]=predict(n,X[v]); P[1:,v]=chips(n,X[v],8)
    a=np.array([[*stats(p,y),jk(p,y)*100] for p in P]); print('cp',cp,'part',part,'| ideal [acc N S V F jk]',a[0].round(2),'| 8 chips mean',a[1:].mean(0).round(2),flush=True)
