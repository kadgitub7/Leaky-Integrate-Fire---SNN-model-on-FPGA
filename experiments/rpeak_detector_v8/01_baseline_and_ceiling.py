"""Reproduce the handoff baseline; audit leads, annotation accuracy and timing ceiling."""
from rpk_common import *
D = load_all()
@njit
def base(h2, tau, k, refr, win):
    out=[]; ph=h2[0]; dec=np.exp(-1/tau); last=-10**9; gate=-1
    for i in range(1,len(h2)):
        ph=max(h2[i],ph*dec)
        if gate<0:
            if i-last>refr and h2[i]>k*ph: gate=i
        else:
            if h2[i]<h2[i-1]: out.append(i); last=i; gate=-1
            elif i-gate>win: gate=-1
    return np.array(out,dtype=np.float64)
def hpf(x,w=72):
    c=np.cumsum(np.r_[0.,x]); n=np.arange(1,len(x)+1); lo=np.maximum(n-w,0)
    return x-(c[n]-c[lo])/(n-lo)
T=np.zeros(3); E=[]
print('leads:',{str(d['rec']):list(map(str,d['leads'])) for d in D if d['leads'][0]!='MLII'})
for d in D:
    r=score(base(hpf(d['x'][0].astype(float))**2,720.,.5,108,54)/FS,d); T+=r[:3]; E.append(r[3]*FS)
e=np.concatenate(E); print('BASELINE beats %d Se %.2f PPV %.2f'%(T[0]+T[1],*summary(*T)),'FN %d FP %d'%(T[1],T[2]),
  'exact %.1f ±1 %.1f P95 %.1fms'%((abs(e)<.5).mean()*100,(abs(e)<1.5).mean()*100,np.percentile(abs(e),95)/.36))
# Ceiling: non-causal argmax of |x-local median| around the annotation itself
print('\nannotation offset from nearest true signal extremum, by record (samples): non-causal best case')
rows=[]
for d in D:
    x=d['x'][0].astype(float); a=d['ann'][(d['ann']>720)&(d['ann']<len(x)-100)]
    W=np.arange(-18,19); seg=x[a[:,None]+W]; bl=np.median(x[a[:,None]+np.arange(-36,37)],1)
    o=W[np.argmax(abs(seg-bl[:,None]),1)]
    # nearest local extremum of raw signal
    s=np.diff(seg,axis=1); ext=(s[:,:-1]*s[:,1:]<=0)
    dist=np.where(ext,abs(W[1:-1]),99).min(1)
    rows.append((d['rec'],np.median(o),(abs(o)<1.5).mean()*100,np.percentile(abs(o),95),(dist<=1).mean()*100,len(a),o))
o=np.concatenate([r[-1] for r in rows])
print('ALL: |offset|<=1 %.1f%%  P95 %.1f samples; after removing per-record median: <=1 %.1f%%'%((abs(o)<1.5).mean()*100,np.percentile(abs(o),95),
  np.mean(np.concatenate([abs(r[-1]-r[1])<1.5 for r in rows]))*100))
print('rec med within1 p95 localext<=1'); 
for r in sorted(rows,key=lambda r:r[2])[:24]: print('%d %5.1f %5.1f %5.1f %5.1f'%r[:5])
