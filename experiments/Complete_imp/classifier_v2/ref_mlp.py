"""Reference: unconstrained software MLP (old recipe) under the same DS1 patient-wise folds."""
import numpy as np; from data import load; from sklearn.neural_network import MLPClassifier
X,y,r,_,_,_=load(); recs=np.unique(r); f=np.random.default_rng(0).permutation(len(recs))%4; A=[]
for k in range(4):
    v=np.isin(r,recs[f==k]); m=MLPClassifier((64,),max_iter=60,random_state=42,early_stopping=True,alpha=1e-4,batch_size=512).fit(X[~v],y[~v]); p=m.predict(X[v]); A.append((v.sum(),[(p==y[v]).mean()]+[(p[y[v]==c]==c).mean() if (y[v]==c).any() else np.nan for c in range(4)]))
print('software MLP [acc N S V F]',np.round([100*np.nansum([w*x[i] for w,x in A])/sum(w for w,x in A if not np.isnan(x[i])) for i in range(5)],2))
