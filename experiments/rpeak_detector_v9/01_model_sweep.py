"""Choose re-trigger and slope-filter values on DS1; report DS2 untouched."""
from model9 import *
UP=2; D=load_all(UP); A=[d for d in D if d['rec'] in DS1]; B=[d for d in D if d['rec'] in DS2]
print('v8 (no re-trigger)  ',line(run9(D,{**P9,'Tw':0.},UP)),flush=True)
base={**P9}
for k,V in (('Tw',(.03,.045,.06,.08)),('mg',(0.,2.,5.,10.,15.)),('fh',(.25,.5,1.,2.)),('tw',(.0005,.001,.002,.004)),('t4',(.001,.0015,.002,.003))):
    for v in V: p={**base,k:v}; print(k,v,'| DS1',line(run9(A,p,UP)),'| +20uV',line(run9(A,p,UP,20.)).split('lag')[1],flush=True)
print('DS2 base',line(run9(B,base,UP)),'| ALL',line(run9(D,base,UP)))
