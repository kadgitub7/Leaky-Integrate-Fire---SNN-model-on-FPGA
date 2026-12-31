"""tables of the INCART test from results/incart_incart.npz (made once by incart.py): per class, n = S variant, per record, patients of the same Holter, ten simulated chips (feature, ReRAM and neuron errors of chips2.py; same triggers and the same delays for all chips)"""
import os,sys; os.environ.update(WTS='weights_v2',SO_='.75,1.5,.8,2.5,1.5,3.14,6.4,5.34'); os.environ.pop('CO',None); sys.argv=['x']
from chips2 import *
import wfdb; z=np.load(f'{R_}/incart_incart.npz'); H,y,I,M,rec=z['H'],z['y'],z['I'],z['M'],z['rec']; W='C:/Users/kadhi/ecg_data/work_incart'; Y=np.r_[y,M]; RR=np.r_[rec,z['Mrec']]
def table(P,Y,t):
    print(f'{t}: {len(Y)} beats, accuracy {100*(P==Y).mean():.2f}, j-kappa {100*jk(P,Y):.1f}'); 
    for c in range(5):
        r=100*(P[Y==c]==c).mean() if (Y==c).any() else np.nan; q=100*(Y[P==c]==c).mean() if (P==c).any() else np.nan; print(f'   {"NSVFQ"[c]} {(Y==c).sum()} beats, recall {r:.2f}, precision {q:.2f}, F1 {2*r*q/max(r+q,1e-9):.1f}')
P=np.r_[I.argmax(1),np.full(len(M),9)]; table(P,Y,'main result, nominal chip'); print('missed',len(M),'(%.2f %%)'%(100*len(M)/len(Y)),'false triggers',z['false'].sum(),'(%.2f %% of the triggers)'%(100*z['false'].sum()/z['trig'].sum())); print('confusion, rows annotated NSVFQ, columns NSVFQ+missed\n',np.array([[((Y==a)&(P==b)).sum() for b in (0,1,2,3,4,9)] for a in range(5)]))
a=np.array([100*(P[RR==r]==Y[RR==r]).mean() for r in np.unique(RR)]); o=np.argsort(a); print('per record: median %.2f, below 90 %%: %d, below 80 %%: %d; worst:'%(np.median(a),(a<90).sum(),(a<80).sum()),[(f'I{int(np.unique(RR)[i])-9000:02d}',round(float(a[i]),1),''.join(f'{"NSVFQ"[c]}{((RR==np.unique(RR)[i])&(Y==c)).sum()} ' for c in range(5) if ((RR==np.unique(RR)[i])&(Y==c)).any())) for i in o[:10]])
rng=np.random.default_rng(0); u=np.unique(RR); G_={r:(P[RR==r]==Y[RR==r]) for r in u}; B=[np.concatenate([G_[r] for r in rng.choice(u,len(u))]).mean()*100 for _ in range(1000)]; print('95 %% interval by drawing records: %.1f to %.1f'%tuple(np.percentile(B,[2.5,97.5])))
# symbol of every annotated beat, for the n = S variant
D=set(); ns=0
for r in u: s=np.load(f'{W}/{int(r)}.npz'); k=(s['sym']=='n').sum(); ns+=k; k and D.add(f'I{int(r)-9000:02d}:{k}')
print('beats with symbol n:',ns,sorted(D))
n,_,_=load(); p=par(); X=H*(1+KS)-KS*CK+KO; A=[]
for s in range(10):
    q=np.random.default_rng(1000+s); q.normal(); x=X*(1+SG*q.normal(size=8))+SO*q.normal(size=8); h=(x+KS*CK-KO)/(1+KS); t=torch.Generator().manual_seed(100+s); gs=tuple(spread(v.detach(),SIGG,t) for v in n.conduct()); off,mi=draw(BASE,n.H,t); Pc=np.r_[np.concatenate([currents(gs,b,p,off,mi).numpy().argmax(1) for b in np.array_split(h,40)]),np.full(len(M),9)]; A.append(stats(Pc,Y)[:5])
A=np.array(A); print('ten chips, accuracy and recall N S V F: mean',A.mean(0).round(2),'worst accuracy %.2f'%A[:,0].min(),'single',A[:,0].round(2))
Sg=I.sum(1); print('sum of the class currents, uA: mean %.1f; classification energy %.2f nJ (formula of energy_v10.py)'%(Sg.mean(),5.752+.00947*Sg.mean()*0+(.00947*Sg).mean()))
