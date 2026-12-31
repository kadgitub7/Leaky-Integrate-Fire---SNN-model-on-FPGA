"""Chapter 21 tables for the FINAL weights: evaluates the stored DS2 answers results/all_DS2_weights_v2.npz (made once on 28 December, not scored again); energy from energy_v10.npz. same formulas as report_all.py"""
import os,sys,json,numpy as np,warnings; warnings.filterwarnings('ignore'); sys.argv=['x','DS2']; os.environ.setdefault('TRIG','first')
from ftwin import *; from exp_cp import jk
z=np.load('results/all_DS2.npz'); a=np.load('results/all_DS2_weights_v2.npz'); assert (z['fire']==a['fire']).all() and (z['y']==a['y']).all(); e=np.load('results/energy_v10.npz')['E']; rec,y=a['rec'],a['y']; p=a['I'].argmax(1); ok=y>=0
o=np.load('results/report_DS2.npz'); n0=ok.sum(); assert (o['Y'][:n0]==y[ok]).all(); my=o['Y'][n0:]; mr=o['Q'][n0:]; assert (o['P'][n0:]==9).all()
P=np.r_[p[ok],np.full(len(my),9)]; Y=o['Y']; Q=o['Q']; n=len(Y); C=np.array([[((Y==i)&(P==b)).sum() for b in (0,1,2,3,4,9)] for i in range(5)]); ids=np.unique(Q); H={k:((P==Y)[Q==k].sum(),(Q==k).sum()) for k in ids}; q=np.random.default_rng(0)
bs=[(lambda s:sum(H[k][0] for k in s)/sum(H[k][1] for k in s))(q.choice(ids,len(ids))) for _ in range(5000)]; acc=(P==Y).mean(); pe=sum((Y==c).mean()*(P==c).mean() for c in range(5)); ac=np.array([u/v for u,v in H.values()]); T=[]; R=[]
for c in range(4): tp=C[c,c]; fn=C[c].sum()-tp; fp=C[:,c].sum()-tp; tn=n-tp-fn-fp; se,pp,sp=tp/(tp+fn),tp/(tp+fp),tn/(tn+fp); T.append(['NSVF'[c],int(tp+fn),int(tp),se*100,pp*100,sp*100,200*se*pp/(se+pp)])
for k in ids:
    m=Q==k; r=[(100*(P[m&(Y==c)]==c).mean() if (m&(Y==c)).any() else None) for c in range(4)]; t=rec==k; R.append([int(k),int(m.sum()),100*(P==Y)[m].mean(),*r,int((mr==k).sum()),int((t&~ok).sum()),float(np.nanmean(e[t])),int((P!=Y)[m].sum())])
D=dict(n=n,acc=100*acc,ci=[100*np.percentile(bs,2.5),100*np.percentile(bs,97.5)],recmean=100*ac.mean(),recmed=100*np.median(ac),kappa=(acc-pe)/(1-pe),jk=100*jk(P,Y),mf1=np.mean([t[-1] for t in T])/100,errors=int((P!=Y).sum()),no232=100*(P==Y)[Q!=232].mean(),no202=100*(P==Y)[Q!=202].mean(),no113=100*(P==Y)[Q!=113].mean(),S_no232=100*(P[(Y==1)&(Q!=232)]==1).mean(),C=C.tolist(),cls=T,rec=R)
json.dump(D,open('results/report_v2.json','w'),indent=0,default=float); [print(k,v) for k,v in D.items()]
