"""every beat of a patient set through the refitted classifier model: retrained weights (file named by WTS) against the weights of 26 December (all_<set>_refit.npz); missed beats count as wrong.
usage: WTS=weights_v2 scorev2.py DS1|DS2 -> results/all_<set>_<WTS>.npz, printed report. Always with the scoring triggers (electrode noise included), also when TRIG=first is set for the transistor bench"""
import sys,os; os.environ.pop('TRIG',None); S=sys.argv[1]; T=os.environ.get('WTS','weights'); sys.argv=['x']
from cornercls import *; from clsmodel import *; from exp3 import missed; from net_stats import stats as st_,jk,prec
n,c,h=load(); p=par(); a=np.load(f'{R_}/all_{S}.npz'); V=a['V']; H=V[:,:8]-V[:,8:9]; I=np.concatenate([cur2(n,x,p) for x in np.array_split(H,40)]); np.savez(f'{R_}/all_{S}_{T}.npz',I=I,rec=a['rec'],y=a['y'],fire=a['fire']); I0=np.load(f'{R_}/all_{S}_refit.npz')['I']; y=a['y']; ok=y>=0; M=missed(getattr(g,S)); Y=np.r_[y[ok],M]; k=len(M); r=a['rec'][ok]; y_=y[ok]; L='NSVFQ'
def rep(I,t):
    P=np.r_[I[ok].argmax(1),np.full(k,9)]; C=np.array([[((Y==i)&(P==j)).sum() for j in (0,1,2,3,4,9)] for i in range(5)]); N=len(Y); acc=(P==Y).mean(); pe=sum((Y==i).mean()*(P==i).mean() for i in range(5)); print(f'\n{S} {t}: accuracy {acc*100:.2f} % of {N} beats, kappa {(acc-pe)/(1-pe):.3f}, j-kappa {jk(P,Y):.3f}'); f=[]
    for i,q in enumerate(L):
        tp=C[i,i]; re=tp/max(1,(Y==i).sum()); pr=tp/max(1,(P==i).sum()); fp=((P==i)&(Y!=i)).sum(); f.append(2*re*pr/max(1e-9,re+pr)); print(f'  {q}: beats {(Y==i).sum()}, recall {re*100:.2f}, precision {pr*100:.2f}, specificity {100*(1-fp/(Y!=i).sum()):.2f}, F1 {f[-1]*100:.2f} | called N S V F Q missed',C[i].tolist())
    print(f'  macro F1 of N S V F {np.mean(f[:4]):.3f}'); return P[:-k] if k else P
def ci(m,q=0):
    w=np.array([((m==y_)[r==u].sum(),(r==u).sum()) for u in np.unique(r)]); g_=np.random.default_rng(1); b=[(lambda j:w[j,0].sum()/w[j,1].sum()*100)(g_.integers(0,len(w),len(w))) for _ in range(4000)]; return tuple(np.percentile(b,[2.5,97.5]).round(1))
m0=rep(I0,'weights of 26 December'); m1=rep(I,T); print('\ndecisions changed',(m0!=m1).sum(),'of',len(Y),'| 95 % interval if other patients were drawn: before',ci(m0),'now',ci(m1))
D=[(100*((m1==y_)[r==q].mean()-(m0==y_)[r==q].mean()),int(q)) for q in np.unique(r)]; print('records better',sum(d>0 for d,_ in D),'worse',sum(d<0 for d,_ in D),'| largest changes, points:',[(q,round(d,2)) for d,q in sorted(D,key=lambda t:-abs(t[0]))[:8]])
if S=='DS2':
    z=r==232; za=np.r_[z,np.isin(np.arange(k),[])] ; A=lambda m,s:100*((m==y_)&s).sum()/s.sum()
    for t,m in (('before',m0),('now',m1)): s=y_==1; print(f'{t}: record 232 S found {((m==1)&s&z).sum()} of {(s&z).sum()}, other records {((m==1)&s&~z).sum()} of {(s&~z).sum()} | triggered beats without record 232: accuracy {A(m,~z):.2f} %')
srt=np.sort(I[ok],1); q=srt[:,-1]-srt[:,-2]; print('margin between the two largest currents, uA: 5 % below',np.percentile(q,5).round(2),', median',np.median(q).round(2))
