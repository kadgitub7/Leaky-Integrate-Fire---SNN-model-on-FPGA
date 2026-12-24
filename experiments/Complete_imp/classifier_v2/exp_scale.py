"""Why is v2 below the software MLP? Held-out DS1 patients, 4 folds. usage: exp_scale.py scaling(sd|span) noise cp partition"""
import sys,warnings; warnings.filterwarnings("ignore"); import numpy as np,torch; torch.set_num_threads(1); torch.set_flush_denormal(True)
from net_fast import *; from data import load
def span_scale(Xraw,lo=.5,hi=99.5):   # full scale of each channel = where 99 % of the training beats lie (rounded out by 10 %), not +-4 sd
    a,b=np.percentile(Xraw,[lo,hi],axis=0); c=(a+b)/2; h=(b-a)/2*1.1; c[[0,1,2,5]]=0.; h=np.where(np.isin(np.arange(8),[0,1,2,5]),np.maximum(abs(a),abs(b))*1.1,h); return c,h
if __name__=='__main__':
    kind,noise,cp,part=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]); X,y,r,_,_,_=load(); z=np.load('../validation/circuit_features_cache.npz')
    if kind=='span': c,h=span_scale(z['X_tr']); X=((z['X_tr']-c)/h*4).astype('f4')
    if kind[:3]=='abs': c,h=span_scale(z['X_tr']); X=((z['X_tr']-c)/h*4).astype('f4'); s=[int(q) for q in kind[3:]]; X[:,s]=2*np.minimum(abs(X[:,s]),4)-4   # rectified channels, shifted to use the whole row range
    recs=np.unique(r); f=np.random.default_rng(part).permutation(len(recs))%4; P=np.zeros(len(y),int); M=[]
    for k in range(4):
        v=np.isin(r,recs[f==k]); n=fit(X[~v],y[~v],k,noise=noise,cp=cp,epochs=16); P[v]=predict(n,X[v]); M.append(mc(n,X[v],y[v],N=6)*[[v.sum()]+[(y[v]==c).sum() for c in range(4)]])
    M=np.nansum(M,0)/[[len(y)]+[(y==c).sum() for c in range(4)]]
    print(kind,'noise',noise,'cp',cp,'part',part,'| clean',np.round(stats(P,y),2),'| chips',np.round(M.mean(0),2),flush=True)
