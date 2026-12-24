"""F3 and F4 were defined without sign in the original feature study; the circuits keep the sign. usage: abs_test.py i/n"""
from feat_swap import *
X,y,r,Xt,yt,rt=load(); z=np.load('../validation/circuit_features_cache.npz'); X,Xt=z['X_tr'],z['X_te']; J=[('|F4|',[1]),('|F3|',[5]),('|F3| and |F4|',[1,5]),('signed',[])]; i,n=map(int,sys.argv[1].split('/'))
for nm,s in J[i::n]: A,B=X.copy(),Xt.copy(); A[:,s]=abs(A[:,s]); B[:,s]=abs(B[:,s]); report(nm,A,y,r,B,yt)
