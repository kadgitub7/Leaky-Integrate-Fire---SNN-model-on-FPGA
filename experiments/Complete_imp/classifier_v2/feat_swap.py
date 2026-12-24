"""Which feature definitions separate the old 96 % (software-style features) from the circuit features? Plain software MLP 8-64-5, 5 seeds trained side by side.
usage: feat_swap.py i/n   (runs every n-th configuration)"""
import sys,warnings; warnings.filterwarnings('ignore'); import numpy as np,torch; torch.set_num_threads(1); torch.set_flush_denormal(True)
from data import load; from net import stats
def mlp(X,y,Xe,S=5,H=64,ep=14,bs=512,lr=2e-3,seed=0):
    torch.manual_seed(seed); d=X.shape[1]; W=[(torch.randn(S,d,H)*(2/d)**.5*.7).requires_grad_(),torch.zeros(S,1,H,requires_grad=True),(torch.randn(S,H,5)*.1).requires_grad_(),torch.zeros(S,1,5,requires_grad=True)]
    f=lambda x:torch.relu(x@W[0]+W[1])@W[2]+W[3]; X,y,Xe=torch.tensor(X),torch.tensor(y).long(),torch.tensor(Xe); o=torch.optim.AdamW(W,lr,weight_decay=1e-3); T=ep*(len(X)//bs); s=torch.optim.lr_scheduler.CosineAnnealingLR(o,T)
    for e in range(ep):
        p=torch.randperm(len(X))
        for i in range(len(X)//bs):
            j=p[i*bs:(i+1)*bs]; l=torch.nn.functional.cross_entropy(f(X[j].expand(S,-1,-1)).reshape(-1,5),y[j].repeat(S)); o.zero_grad(); l.backward(); o.step(); s.step()
    with torch.no_grad(): return f(Xe.expand(S,-1,-1)).argmax(2).numpy()
def report(name,A,y,r,B,yt,cv=True):
    m,s=A.mean(0),A.std(0); rb=lambda Z:np.clip((Z-np.median(A,0))/(np.percentile(A,99)-0 if 0 else (np.percentile(A,99,0)-np.percentile(A,1,0))/4+1e-9),-4,4).astype('f4')   # robust scale, clipped like a real circuit
    A2,B2=rb(A),rb(B); q=mlp(A2,y,B2); t=np.array([stats(p,yt) for p in q]); out='%-26s DS2 %.2f +- %.2f [N S V F] %s'%(name,t[:,0].mean(),t[:,0].std(),t.mean(0)[1:].round(1))
    if cv:
        recs=np.unique(r); a=[]
        for part in (0,1):
            f=np.random.default_rng(part).permutation(len(recs))%4; P=np.zeros((5,len(y)),int)
            for k in range(4): v=np.isin(r,recs[f==k]); P[:,v]=mlp(A2[~v],y[~v],A2[v],ep=10)
            a+=[stats(p,y) for p in P]
        a=np.array(a); out+=' | DS1 held-out %.2f +- %.2f %s'%(a[:,0].mean(),a[:,0].std(),a.mean(0)[1:].round(1))
    print(out,flush=True)
def both():
    X,y,r,Xt,yt,rt=load(); z=np.load('../validation/circuit_features_cache.npz'); X,Xt=z['X_tr'],z['X_te']; d=np.load('../classifier/features_8_cache.npz'); K=list(d); D=[]
    k=[q for q in K if d[q].ndim==2]; l=[q for q in K if d[q].ndim==1]; import generate_circuit_feature_cache as g
    for Zd,Yd,yy,rr in ((d[k[0]],d[l[0]],y,r),(d[k[1]],d[l[1]],yt,rt)):
        o=np.full((len(yy),8),np.nan); p=0
        for q in dict.fromkeys(rr):      # the old cache keeps the first and last beat of each record, the new one drops them; record 123 is absent in the old one
            i=np.where(rr==q)[0]; n=len(i)
            if (Yd[p+1:p+1+n]==yy[i]).mean()>.999 and len(Yd[p+1:p+1+n])==n: o[i]=Zd[p+1:p+1+n]; p+=n+2
            else: print('record',q,'not in the old cache')
        assert p==len(Yd),(p,len(Yd)); D.append(o)
    return X,y,r,D[0],Xt,yt,rt,D[1]
if __name__=='__main__':
    X,y,r,D,Xt,yt,rt,Dt=both(); k=~np.isnan(Dt[:,0]); Xt,yt,Dt=Xt[k],yt[k],Dt[k]; N=['F1 rr','F4 instab L1','F2 asym','F5 P wave','F6 width','F3 instab L0','F7 slope','F8 symmetry']
    J=[('circuit features',[]),('all software features',list(range(8)))]+[('circuit, software '+N[i],[i]) for i in range(8)]; i,n=map(int,sys.argv[1].split('/'))
    for nm,s in J[i::n]: A,B=X.copy(),Xt.copy(); A[:,s]=D[:,s]; B[:,s]=Dt[:,s]; report(nm,A,y,r,B,yt)
