"""NFET-resistor slope sensor: I0, Cf against comparator offset and noise. DS1 only."""
from model9 import *; UP=4; A=[d for d in load_all(UP) if d['rec'] in DS1]; [domref(d,UP) for d in A]
w=lambda R,L:(lambda e:'%.1f'%((abs(e-L)<=1).mean()*100))(np.concatenate([r[3] for r in R]))
for I0 in (10.,20.,40.,80.):
    for tau in (.7,1.3,2.):
        p={**P9,'I0':I0,'Cf':I0/26.7*tau}; R=run9(A,p,UP); L=np.median(np.concatenate([r[3] for r in R])); o=[w(run9(A,{**p,'os':v},UP),L) for v in (-2.,2.)]; n=[w(run9(A,p,UP,z),L) for z in (10.,20.)]
        print('I0 %3.0f pA tau %.1f Cf %.2f |'%(I0,tau,p['Cf']),line(R),'| w1 at Vos -2,+2 mV',*o,'| 10,20 uV',*n,flush=True)
