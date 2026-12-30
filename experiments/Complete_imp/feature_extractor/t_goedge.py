"""rise time of the real go pulse (10 to 90 % of the internal supply) in all front-end corner runs; only edges that the solver resolved with steps under 200 ns count. usage: t_goedge.py"""
import glob,os,re,numpy as np; os.environ.setdefault('TRIG','first')
from corner import SV
TMP=os.environ['TEMP'].replace('\\','/')+'/clf2/'; j=SV.index('v(go)')+1; R={}
for f in sorted(glob.glob(TMP+'cor_*_v10*.txt')):
    m=re.search(r'_(ss|tt|ff|sf|fs)_v10(_t\d+)?\.txt$',f)
    if not m or 'progress' in f: continue
    d=np.loadtxt(f,skiprows=1,usecols=(0,j)); t,g=d.T; v=g.max()
    for i in np.where((g[1:]>v/2)&(g[:-1]<=v/2))[0]:
        a=i
        while a>0 and g[a]>.1*v: a-=1
        b=i+1
        while b<len(t)-1 and g[b]<.9*v: b+=1
        R.setdefault(m[1]+(m[2] or ''),[]).append(((t[b]-t[a])*1e6,np.diff(t[a:b+1]).max()*1e6))
for c,x in R.items(): x=np.array(x); k=x[:,1]<.2; print(f'{c:8s} edges {len(x)}, resolved {k.sum()} | 10-90 % rise of the resolved ones, us: median {np.median(x[k,0]) if k.any() else np.nan:.3f} largest {x[k,0].max() if k.any() else np.nan:.3f} | all: largest interval {x[:,0].max():.3f}, largest step {x[:,1].max():.3f}')
