"""Frozen weights on DS2, simulated chips. usage: ds2_chips.py run i   (20 chips, stream i) | ds2_chips.py report"""
from exp_cp import *; from t_mc import load_net
X,y,r=load()[3:]
def f1(p,y,c): t=((p==c)&(y==c)).sum(); return 2*t/max((p==c).sum()+(y==c).sum(),1)
if sys.argv[1]=='run':
    i=int(sys.argv[2]); np.save(f'results/ds2_dec{i}.npy',chips(load_net(),X,20,seed=100+i).astype('i1'))
else:
    P=np.concatenate([np.load(f'results/ds2_dec{i}.npy') for i in (0,1)]); n=predict(load_net(),X); recs=np.unique(r); g=np.random.default_rng(0)
    q=lambda p:np.array([*stats(p,y),jk(p,y)*100,100*np.mean([f1(p,y,c) for c in range(4)])]); a=np.array([q(p) for p in P]); np.save('results/ds2_mc.npy',a)
    print('columns: acc, recall N S V F, j-kappa, macro F1 (N S V F)'); print('nominal chip',q(n).round(2)); print('always answering N: %.2f %%'%((y==0).mean()*100))
    print(len(a),'chips: mean',a.mean(0).round(2),'sd',a.std(0).round(2)); print('worst acc %.2f, 5th percentile %.2f, chips >= 93: %d, >= 94: %d'%(a[:,0].min(),np.percentile(a[:,0],5),(a[:,0]>=93).sum(),(a[:,0]>=94).sum()))
    ok=n==y; c=[ok[r==k].sum() for k in recs]; m=[(r==k).sum() for k in recs]; c,m=np.array(c),np.array(m); b=g.integers(0,len(recs),(10000,len(recs))); d=c[b].sum(1)/m[b].sum(1)*100
    print('95 %% interval over patients (bootstrap of the 22 records) %.1f to %.1f'%tuple(np.percentile(d,[2.5,97.5]))); w=recs!=232; print('without record 232: %.2f'%(c[w].sum()/m[w].sum()*100))
