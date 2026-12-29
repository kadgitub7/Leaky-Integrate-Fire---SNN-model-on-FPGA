"""recall and precision per class of the transistor classifier on DS2: model on all triggered beats plus the weighted difference seen in the 110 close beats (the 176 ordinary beats all agree). usage: cmpclass.py"""
import os; os.environ.setdefault('TRIG','first')
import numpy as np
from recheck import final
a=np.load('results/all_DS2.npz'); m=np.load('results/smp_DS2.npz'); I,y=a['I'],a['y']; P=I.argmax(1); r=np.random.default_rng(0); NH=round(len(y)*.05); j=np.where(m['low'])[0]
for S in ('DS2','DS2n'):
    o=final(S); q=np.argsort(o['pos']); d,lab,md=o['dec'][q][j],o['lab'][q][j],P[o['id'][q]][j]; print(S)
    for c,n in enumerate('NSVF'):
        hit=((d==c)&(lab==c))*1.-((md==c)&(lab==c)); fp=((d==c)&(lab!=c))*1.-((md==c)&(lab!=c)); T,F,n_=((P==c)&(y==c)).sum(),((P==c)&(y!=c)).sum(),(y==c).sum()
        f=lambda k:(100*(T+NH*hit[k].mean())/n_,100*(T+NH*hit[k].mean())/(T+F+NH*(hit[k].mean()+fp[k].mean()))); b=np.percentile([f(r.integers(0,len(j),len(j))) for _ in range(4000)],[2.5,97.5],axis=0); e=f(np.arange(len(j)))
        print(f'   {n} recall {100*T/n_:.1f} -> {e[0]:.1f} ({b[0][0]:.1f} to {b[1][0]:.1f}), precision {100*T/(T+F):.1f} -> {e[1]:.1f} ({b[0][1]:.1f} to {b[1][1]:.1f})')
    print('   close beats annotated S:',(lab==1).sum(),'right by transistors',((d==1)&(lab==1)).sum(),'by model',((md==1)&(lab==1)).sum(),'| others called S by transistors',((d==1)&(lab!=1)).sum(),'by model',((md==1)&(lab!=1)).sum())
