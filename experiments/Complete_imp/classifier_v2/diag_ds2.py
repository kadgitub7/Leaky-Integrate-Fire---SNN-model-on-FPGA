"""Diagnosis only (not used to choose anything): where did v2 lose accuracy on DS2 against the software MLP?  usage: diag_ds2.py sd|span noise cp seed ..."""
from exp_scale import *
X,y,r,Xt,yt,rt=load(); z=np.load('../validation/circuit_features_cache.npz'); keep=rt!=123   # history numbers leave record 123 out; both are printed
c,h=span_scale(z['X_tr']); XS={'sd':(X,Xt),'span':(((z['X_tr']-c)/h*4).astype('f4'),((z['X_te']-c)/h*4).astype('f4'))}
for a in sys.argv[1:]:
    kind,noise,cp,seed=a.split(','); A,B=XS[kind]; n=fit(A,y,int(seed),noise=float(noise),cp=float(cp),epochs=16); m=mc(n,B,yt,N=8); p=predict(n,B)
    print(a,'| clean',np.round(stats(p,yt),2),'without 123 %.2f'%((p==yt)[keep].mean()*100),'| 8 chips',np.round(m.mean(0),2),'min %.2f'%m[:,0].min(),flush=True)
