"""electrode amplifier + R-peak detector alone in a corner, started several beats earlier, so that threshold and held peak are this corner's own and not the typical corner's moved over: is a late first trigger in a short window real?
usage: leadin.py corner record t0 T        (t0, T as in corner.py: same settings; VS=0.879 = another supply)"""
import sys; A=sys.argv[1:]; sys.argv=['x','none']
import os,corner,e2e,re,numpy as np
if os.environ.get('VS'): c_=list(corner.C0[A[0]]); c_[0]=float(os.environ['VS']); corner.C0[A[0]]=tuple(c_)      # another supply for the same process corner
co,k,t0,T=A[0],A[1],float(A[2]),float(A[3]); W='trig ecg0 d_e d_vth d_ph d_arm d_win d_refr d_cz d_vref d_sp'.split(); keep={}
class Stop(Exception): pass
def runt(name,n,T,**kw):
    n=re.sub(r'(?m)^(Xf |Xfe1 |Bh1\d ).*\n(\+.*\n)*','',n); n=re.sub(r'(?m)^\.save .*$','.save '+' '.join(f'v({x})' for x in W)+' i(vdd) i(vdt)',n); n=re.sub(r'(?m)^(wrdata \S+) .*$',lambda m:m[1]+' '+' '.join(f'v({x})' for x in W)+' i(vdd) i(vdt)',n)
    n='\n'.join(l if not l.startswith('.ic') else re.sub(r' v\((xf|xfe1)\.[^)]*\)=\S+','',l) for l in n.split('\n')); keep['d']=orig(name.replace('cor_','lead_')+os.environ.get('VS',''),n,T,**kw); raise Stop
orig=corner.runt; corner.runt=runt
try: corner.go(co,k,t0,T)
except Stop: pass
d=keep['d']; t=d[:,0]; h=d[:,1].max()/2; f=t[1:][(d[1:,1]>h)&(d[:-1,1]<=h)&(t[1:]>.05)]; R=np.array(e2e.record(k)[1],float); R=(R/e2e.FU if R.max()>2000 else R)-t0; R=R[(R>.05)&(R<T-.02)]
print(co,k,t0,'beats and triggers around them, ms:'); 
for r in R: q=f[(f>r-.1)&(f<r+.12)]; j=np.searchsorted(t,r-.03); print(f'  R {r:7.4f}: first {(q[0]-r)*1e3 if len(q) else np.nan:7.1f}, all {np.round((q-r)*1e3,1).tolist()} | before the beat: signal rests {d[j,3]*1e3:.1f}, threshold {d[j,4]*1e3:.1f}, held peak {d[j,5]*1e3:.1f}; beat peak {d[(t>r-.03)&(t<r+.03),3].max()*1e3:.1f} mV',flush=True)
