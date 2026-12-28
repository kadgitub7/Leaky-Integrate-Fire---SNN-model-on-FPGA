"""solver quality of front-end runs: how quiet is the common level vcm while the features are held? it is a follower with 50 pF and cannot really move. usage: jit.py tag ..."""
import sys,os,numpy as np
T=os.environ['TEMP']+'/clf2/'
for tag in sys.argv[1:]:
    p=T+tag+'.txt'
    if not os.path.exists(p): print(tag,'no file'); continue
    d=np.loadtxt(p); t=d[:,0]; vc=d[:,3]*1e3; v=d[:,1].max(); q=np.flatnonzero((d[1:,1]>v/2)&(d[:-1,1]<=v/2)&(t[1:]>.05))
    for tr in q[:2]:
        f=t[tr]; m=(t>f+.01)&(t<f+.112); u=np.arange(f+.01,min(f+.112,t[-1]),1e-4); x=np.interp(u,t,vc); print(f'{tag:28s} FIRE {f:.4f} rows {len(t)} vcm mean {x.mean():.2f} rms {x.std():.2f} range {x.min():.1f} to {x.max():.1f} mV | before {np.interp(f-.02,t,vc):.1f}')
