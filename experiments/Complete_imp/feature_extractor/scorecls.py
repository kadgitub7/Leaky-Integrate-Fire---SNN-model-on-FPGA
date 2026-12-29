"""every beat of a patient set through the refitted classifier model, weights frozen as trained on 26 December; missed beats count as wrong. usage: scorecls.py DS1|DS2 -> results/all_<set>_refit.npz, printed report"""
import sys; S=sys.argv[1]; sys.argv=['x']
from cornercls import *; from clsmodel import *; from exp3 import missed
n,c,h=load(); p=par(); a=np.load(f'{R_}/all_{S}.npz'); V=a['V']; H=V[:,:8]-V[:,8:9]; I=np.concatenate([cur2(n,x,p) for x in np.array_split(H,40)]); np.savez(f'{R_}/all_{S}_refit.npz',I=I,rec=a['rec'],y=a['y'],fire=a['fire']); y=a['y']; ok=y>=0; M=missed(getattr(g,S)); Y=np.r_[y[ok],M]
def rep(I,t):
    P=np.r_[I[ok].argmax(1),np.full(len(M),9)]; C=np.array([[((Y==i)&(P==j)).sum() for j in (0,1,2,3,4,9)] for i in range(5)]); N=len(Y); acc=(P==Y).mean(); pe=sum((Y==i).mean()*(P==i).mean() for i in range(5)); print(f'\n{S} {t}: accuracy {acc*100:.2f} % of {N} beats, kappa {(acc-pe)/(1-pe):.3f}')
    f=[]
    for i,q in enumerate('NSVFQ'):
        tp=C[i,i]; r=tp/max(1,(Y==i).sum()); pr=tp/max(1,(P==i).sum()); fp=((P==i)&(Y!=i)).sum(); f.append(2*r*pr/max(1e-9,r+pr)); print(f'  {q}: beats {(Y==i).sum()}, recall {r*100:.2f}, precision {pr*100:.2f}, specificity {100*(1-fp/(Y!=i).sum()):.2f}, F1 {f[-1]*100:.2f} | called N S V F Q missed',C[i].tolist())
    print(f'  macro F1 of N S V F {np.mean(f[:4]):.3f}'); return P
p0=rep(a['I'],'old model'); p1=rep(I,'refitted model'); k=len(M); r=a['rec'][ok]; print('\ndecisions changed',(p0!=p1).sum(),'of',len(Y)); m0,m1=p0[:-k] if k else p0,p1[:-k] if k else p1; y_=y[ok]
D=[(100*((m1==y_)[r==q].mean()-(m0==y_)[r==q].mean()),q) for q in np.unique(r)]; print('records with the largest change, points:',[(int(q),round(d,2)) for d,q in sorted(D,key=lambda t:-abs(t[0]))[:8]])
R=np.unique(r); q=np.random.default_rng(1); w=[( (m1==y_)[r==u].sum(),(r==u).sum()) for u in R]; w=np.array(w); b=[(lambda j:w[j,0].sum()/w[j,1].sum()*100)(q.integers(0,len(R),len(R))) for _ in range(4000)]; print('95 %% interval if other patients were drawn (triggered beats) %.1f to %.1f'%tuple(np.percentile(b,[2.5,97.5])))
