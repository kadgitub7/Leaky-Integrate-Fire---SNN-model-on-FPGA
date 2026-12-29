"""scores without torch: stats (accuracy, recall N S V F, %), jk (j-kappa), prec (precision S V F, %)"""
import numpy as np
def stats(p,y): return np.array([(p==y).mean()]+[(p[y==c]==c).mean() if (y==c).any() else np.nan for c in range(4)])*100
def prec(p,y): return [100*((p==c)&(y==c)).sum()/max(1,(p==c).sum()) for c in (1,2,3)]
def jk(p,y):
    k=y<4; p,y=p[k],y[k]; C=np.array([[((y==a)&(p==b)).sum() for b in range(4)] for a in range(4)],float); n=C.sum(); po=np.trace(C)/n; pe=(C.sum(0)*C.sum(1)).sum()/n**2
    se=lambda c:C[c,c]/max(C[c].sum(),1); pp=lambda c:C[c,c]/max(C[:,c].sum(),1); return .5*(po-pe)/(1-pe)+(se(1)+se(2)+pp(1)+pp(2))/8
