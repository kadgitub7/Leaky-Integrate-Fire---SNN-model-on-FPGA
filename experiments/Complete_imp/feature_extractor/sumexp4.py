"""held-out DS1 comparison of exp4.py, folds of a partition pooled. usage: sumexp4.py [option ...]"""
import sys,numpy as np; O=sys.argv[1:] or ['old','1.3','1.0','1.8']; from net_stats import stats,jk,prec
R={}
for o in O:
    a=[]
    for p in range(4):
        D=[np.load(f'results/trig/e4_{o}_{p}_{k}.npz') for k in range(4)]; P=np.concatenate([d['P'] for d in D],1); y=np.concatenate([d['y'] for d in D]); a.append([[*stats(q,y),jk(q,y)*100,*prec(q,y)] for q in P])
    R[o]=np.array(a)
print('option | accuracy, recall N S V F, j-kappa, precision S V F')
for o,a in R.items():
    print(f'{o:>4} no errors ',a[:,0].mean(0).round(2),'\n     10 chips  ',a[:,1:].mean((0,1)).round(2),'| accuracy per partition',a[:,1:,0].mean(1).round(2),'worst chip per partition',a[:,1:,0].min(1).round(2),'j-kappa',a[:,1:,5].mean(1).round(1))
for o in O[1:]: d=R[o][:,1:]-R[O[0]][:,1:]; print(f'{o} minus {O[0]}, chips: accuracy per partition',d[...,0].mean(1).round(2),'mean %.2f'%d[...,0].mean(),'| recall N S V F',d[...,1:5].mean((0,1)).round(2),'| j-kappa',d[...,5].mean(1).round(2))
