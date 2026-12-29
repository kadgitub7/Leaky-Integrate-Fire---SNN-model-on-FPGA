"""does the model with pin shift, moved reference and bias factor give the transistor classifier's answers, beat by beat? Uses the measured pin voltages of every corner run. usage: t_wakecheck.py -> results/trig/wakecheck.txt"""
import sys; sys.argv=['x']
from cornercls import *; from clsys import DC
import os; R='results'; n,c,h=load(); REF=dict(tt=-3.4e-3,ss=7.6e-3,ff=-26.5e-3); BF=dict(ff=.2347,ss=.326,tt=.2907)
for co in ('tt','ss','ff'):
    for tag in ('','_fix'):
        q=np.load(f'{R}/clscor_{co}{tag}.npz'); k=np.isfinite(q['X'][:,0]); X=q['X'][k]-((DC+REF[co]) if tag else 0); b=BF[co]/.302 if tag else B(q['V'][k][0,8]); I=cur(n,prepb(X,c,h,b),b); p=I.argmax(1); d=q['dec'][k]; s=np.sort(q['I'][k],1); mg=(s[:,-1]-s[:,-2])*1e6; l=q['lab'][k]
        print(co,tag or 'before','beats',len(d),'| model = transistors',(p==d).sum(),'| different:',[(q['key'][k][i],'NSVFQ'[p[i]],'NSVFQ'[d[i]],f'{mg[i]:.1f} uA apart') for i in np.flatnonzero(p!=d)],'| transistors right',(d==l).sum(),'| normal beats called S or V',((l==0)&(d>0)).sum(),'of',(l==0).sum(),'| energy mean %.2f nJ'%np.nanmean(q['E'][k]),flush=True)
