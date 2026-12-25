"""DS2 (22 patients never used for training or for choosing the extractor) with the frozen weights: MIT-BIH signal -> amplifier model -> extractor twin -> classifier twin. usage: score.py [nchips]"""
from train import *; from clsys import iface; from exp_cp import jk
z=np.load(f'{R_}/weights.npz'); c,h=iface(); n=Chip(0); n.w1.data=torch.tensor(z['w1']); n.w2.data=torch.tensor(z['w2']); NM='NSVFQ'
f=f'{R_}/rec/X_ds2_final.npz'
X,y,r=feat(g.DS2); np.savez(f,X=X,y=y,r=r); Z=prep(X,c,h); p=predict(n,Z); np.savez(f'{R_}/ds2_pred.npz',p=p,y=y,r=r)
s=stats(p,y); M=np.array([[((y==a)&(p==b)).sum() for b in range(5)] for a in range(5)]); pr=[M[k,k]/max(1,M[:,k].sum()) for k in range(4)]; re=[M[k,k]/M[k].sum() for k in range(4)]
print('DS2 beats',len(y),'[acc N S V F] %',np.round(s,2),'| precision N S V F %',np.round(np.array(pr)*100,1),'| macro F1 (NSVF)',round(np.mean([2*a*b/max(1e-9,a+b) for a,b in zip(pr,re)]),3),'| j-kappa',round(jk(p,y),3)); print(M); print('per patient',{int(k):round(float((p==y)[r==k].mean()*100),1) for k in np.unique(r)}); print('without 232:',round(float((p==y)[r!=232].mean()*100),2),flush=True)
