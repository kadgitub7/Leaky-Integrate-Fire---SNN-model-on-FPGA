import sys; sys.path.insert(0,'.')
from top9 import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
a=sys.argv[1]; r=int(a.rsplit('_',1)[1]); o=pickle.load(open(os.path.join(RUN,a+'.pkl'),'rb')); T=o['t'][-1]; t,v,ref=ecgseg(r,300.,3.2)
f,x=plt.subplots(6,1,figsize=(13,15),sharex=True); x[0].plot(t,v); L=[float(z) for z in sys.argv[3:5]]
for G,q in ((['h','w','vref'],1),(['e','vth','ph'],2),(['ew','q'],3),(['s','cz','d'],4),(['fire','refr','win','rw'],5)):
    for k in G: m=(o['t']>L[0])&(o['t']<L[1]); x[q].plot(o['t'][m],o[k][m],lw=.8,label=k)
    x[q].legend(loc='upper right')
for y in x: [y.axvline(z,c='r',lw=.4) for z in ref]; y.set_xlim(*L)
plt.tight_layout(); plt.savefig(sys.argv[2],dpi=65); print('ref',ref.round(4),'fires',o['fires'].round(4))
