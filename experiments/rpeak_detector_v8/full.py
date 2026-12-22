"""Gate + localizer model (single lead, MLII). Localizer modes:
 0: fire at next slope reversal after the gate opens
 1: fire when gate open and |amplitude| is falling (slope*amp<0) and |amp|>amin*PHa   (PHa: peak-hold of |amp| not needed -> absolute amin mV)"""
from rpk_common import *
import math
KEYS=['fl','fh','a','ts','k','floor','ta','td','refr','g','tg','ff','fhf','h','amin']
P0=dict(fl=18.,fh=1.,a=.157,ts=.003,k=.5,floor=.14,ta=.034,td=2.47,refr=.3,g=1.17,tg=.16,ff=60.,fhf=1.,h=.02,amin=.1)
LO=dict(fl=8,fh=.3,a=.0,ts=.0005,k=.15,floor=.02,ta=.003,td=.4,refr=.18,g=0.01,tg=.03,ff=25,fhf=.3,h=.002,amin=.005)
HI=dict(fl=60,fh=8,a=1,ts=.02,k=.9,floor=.4,ta=.5,td=10,refr=.33,g=4,tg=.5,ff=110,fhf=5,h=.15,amin=.5)
@njit(cache=True,nogil=True,fastmath=True)
def detect(x,dt,p,mode):
    fl,fh,a,ts,k,flo,ta,td,refr,g,tg,ff,fhf,h,amin=p
    f1=lambda f:1-math.exp(-2*math.pi*f*dt)
    al=f1(fl);ah=f1(fh);af=f1(ff);ahf=f1(fhf);as_=1-math.exp(-dt/ts)
    aa=1-math.exp(-dt/ta);dd=math.exp(-dt/td);dg=math.exp(-dt/tg);c=.01/dt
    y=b=yf=bf=x[0];s=0.;ph=.2;tgd=0.;last=-1e9;tg0=-1.;sg=0.;fire=[];gt=[]
    for i in range(1,len(x)):
        t=i*dt; o=y; y+=al*(x[i]-y); b+=ah*(y-b); e=abs((y-o)*c+a*(y-b)); s+=as_*(e-s)
        o=yf; yf+=af*(x[i]-yf); bf+=ahf*(yf-bf); sl=(yf-o)*c; am=yf-bf
        if s>ph: ph+=aa*(s-ph)
        else: ph*=dd
        tgd*=dg
        if tg0<0:
            if t-last>refr and s>max(flo,k*ph)+tgd: tg0=t; sg=1. if sl>0 else -1.
        if tg0>=0:
            if mode==0: hit=sl*sg<-h
            else: hit=(sl*am<0) and abs(sl)>h and abs(am)>amin
            if hit: fire.append(t);gt.append(tg0);last=t;tg0=-1.;tgd=g*k*ph
            elif t-tg0>.15: tg0=-1.
    return np.array(fire),np.array(gt)
def prim(d): return 0 if d['leads'][0]=='MLII' else 1
def refpeaks(d,up):
    """True peak time [s]: extremum of the interpolated waveform (>=50% of the QRS max deflection) nearest the label."""
    x=d['x'][prim(d)].astype(float); fs=FS*up; a=d['ann']/FS; w=int(.06*fs); W=np.arange(-w,w+1); out=a.copy()
    from scipy.signal import butter,sosfiltfilt
    y=sosfiltfilt(butter(2,min(90,fs*.45),fs=fs,output='sos'),x)
    B=np.arange(-int(.12*fs),int(.12*fs),max(1,up))
    for n,t in enumerate(a):
        c=int(round(t*fs))
        if c-len(B)*up<0 or c+len(B)*up>=len(x): continue
        s=y[c+W]-np.median(y[c+B]); m=abs(s); ext=np.where((np.diff(s)[:-1]*np.diff(s)[1:]<=0))[0]+1
        ext=ext[m[ext]>=.5*m.max()]
        if len(ext):
            q=ext[np.argmin(abs(W[ext]))]; u,v,z=s[q-1],s[q],s[q+1]; den=u-2*v+z
            out[n]=(c+W[q]+(.5*(u-z)/den if abs(den)>1e-9 else 0))/fs
    return out
def with_ref(D,up):
    def j(d):
        f=os.path.join(CACHE,f"ref_{d['rec']}_u{up}.npy")
        if not os.path.exists(f): np.save(f,refpeaks(d,up))
        d['ref']=np.load(f); return d
    with ThreadPoolExecutor(4) as ex: return list(ex.map(j,D))
def ev(d,p,up,mode):
    f,g=detect(d['x'][prim(d)],1/(FS*up),tuple(float(p[k]) for k in KEYS),mode)
    r=score(f,d); a=d['ann']/FS; ref=d['ref'][a>=SETTLE_S]; ok=r[4]>=0; ix=r[4][ok]; q=f>=SETTLE_S
    return r[0],r[1],r[2],(f[q][ix]-ref[ok])*1e3,(g[q][ix]-ref[ok])*1e3,r[3]*1e3
def rep(R,name=''):
    t=np.sum([r[:3] for r in R],0); e=np.concatenate([r[3] for r in R]); g=np.concatenate([r[4] for r in R]); l=np.concatenate([r[5] for r in R]); m=np.median(e)
    return '%s Se %.2f PPV %.2f | fire-peak: med %.2f med|e| %.2f P95 %.1f <=2.8ms %.1f%% | lag removed: P95 %.1f <=2.8 %.1f%% | gate before peak %.1f%% | vs label <=1smp %.1f%% P95 %.1f'%(
      name,*summary(*t),m,np.median(abs(e)),np.percentile(abs(e),95),(abs(e)<=2.8).mean()*100,np.percentile(abs(e-m),95),(abs(e-m)<=2.8).mean()*100,(g<0).mean()*100,(abs(l)<=4.17).mean()*100,np.percentile(abs(l),95))
