"""v9 circuit-equation model = v8 blocks + amplitude path and re-trigger. Voltages in mV about local reference.
 fh  corner of the wide-band amplitude high-pass [Hz] (OTA, tanh-limited)   tw  its rectifier-input pole [s]
 Tw  re-trigger window after each fire [s]    mg  margin over the held amplitude [mV]    ow  re-trigger comparator offset [mV]"""
import os,sys,json
HERE9=os.path.dirname(os.path.abspath(__file__)); V8=os.path.join(HERE9,'..','rpeak_detector_v8'); sys.path.insert(0,V8)
from ckt import *
from scipy.signal import butter,sosfiltfilt,resample_poly
CK9=CK+['fh','tw','Tw','mg','ow','I0','Cf','Icl','os','fq','te','tc','tn']   # I0 [pA] NFET-resistor current, Cf [pF], Icl [pA] clamp diode at 0 V, os [mV] slope-comparator offset; te rectifier output pole [s], tc gate-comparator delay [s], tn lag of the inverted amplitude copy [s]; Cd fixed 4 pF
P8=json.load(open(os.path.join(V8,'design_params.json')))
P9={**P8,'fh':.5,'tw':.001,'Tw':.06,'mg':5.,'ow':0.,'I0':20.,'Cf':1.,'Icl':.005,'os':0.,'Tw':.045,'mg':10.,'fh':.35,'fq':.35,'te':0.,'tc':0.,'tn':0.}   # fq: corner between beats, fh: corner while the gate or the re-trigger window is open [Hz]
@njit(cache=True,nogil=True,fastmath=True)
def sim9(x,noise,dt,p):
    G,f1,t2,SR,F,LK,t3,refr,t4,oc,ol,on,oh,phi,k0,tto,fh,tw,Tw,mg,ow,I0,Cf,Icl,os_,fq,te,tc,tn=p
    D=2*phi; a1=dt*2*math.pi*f1*D; a2=min(dt/t2,.9)*D; a3=dt/t3*D; a4=1-math.exp(-dt/t4); aw0=dt*2*math.pi*fh*D; aw1=dt*2*math.pi*fq*D; busy=False; ap=1-math.exp(-dt/tw)
    H=0.;P=0.;N=0.;ph=60.;V=40.;u0=x[0]*G;y=u0;last=-1e9;arm=False;tg=0.;sg=False;W=0.;Wp=0.;hold=1e9;S=0.;Er=0.;Wn=0.;tov=0.;UT=26.7;NV=39.
    fire=[];first=[];dp=0.
    for i in range(1,len(x)):
        t=i*dt; u=(x[i]+noise[i%len(noise)])*G; H+=u-u0-a1*th((H-oh)/D); W+=u-u0-(aw0 if busy else aw1)*th(W/D); du=u-u0; u0=u
        P+=a2*th((H-P)/D); N+=a2*(th((on-H)/D)-th(N/D))
        if N>350: N=350.
        if N<-350: N=-350.
        d=abs(P-N)/phi; E=max(P,N)-.6931*phi
        if d<8: E+=phi*math.log1p(math.exp(-d))
        if tn>dt: Wn+=dt/tn*(-W-Wn)   # inverted copy lags by tn, common output pole tw
        else: Wn=-W
        d=abs(W-Wn)/phi; R=max(W,Wn)-.6931*phi
        if d<8: R+=phi*math.log1p(math.exp(-d))
        Wp+=ap*(R-Wp); R=Wp
        if te>dt: Er+=dt/te*(E-Er); E=Er   # rectifier output pole
        if E>ph: ph+=min(SR*dt,E-ph)
        ph-=LK*dt*th((ph-F)/D)
        ref=t-last<refr
        tov=tov+dt if (not ref and E+oc>V) else 0.; gate=tov>tc   # gate comparator with propagation delay
        V+=a3*(k0*th((ph-V)/D)-(0. if ref else th(V/D)))
        # slope sensor: Cf ds/dt = -Cd du/dt - I(s), backward Euler (I: NFET resistor, exponential for s<0, saturating for s>0, plus clamp diode)
        z=S; b=S*Cf-4.*du
        for _ in range(12):
            q=math.exp(min(-z/UT,12.)); c=math.exp(min(z/NV,12.)) if z>0 else 0.
            f=Cf*z-b+dt*1e3*(I0*(1-q)+Icl*c); g=Cf+dt*1e3*(I0*q/UT+Icl*c/NV); w=f/g; w=15. if w>15. else (-15. if w<-15. else w); z-=w
            if abs(w)<.005: break
        S=z; dn=-(S-os_); busy=gate or t-last<Tw; s=dn>0
        if not arm:
            if gate or (t-last<Tw and t-last>.0015 and R>hold+mg+ow): arm=True;tg=t;sg=s; re=ref
        elif re and R<=hold+mg+ow: arm=False   # re-arm is only valid while the amplitude exceeds the held peak
        elif s!=sg or t-tg>=tto:
            if s!=sg or not re:
                tf=t-dt*(1-abs(dp)/(abs(dp)+abs(dn)+1e-12)) if s!=sg else t
                if re: fire[-1]=tf
                else: fire.append(tf);first.append(tf)
                last=t;hold=R
            arm=False
        dp=dn
    return np.array(first),np.array(fire)
def domref(d,up):
    """Dominant peak: largest deflection within 80 ms of the label on the noise-free, zero-phase 90 Hz waveform [s]."""
    f=os.path.join(CACHE,'dom_%d_u%d.npy'%(d['rec'],up))
    if os.path.exists(f): return np.load(f)
    fs=FS*up; y=sosfiltfilt(butter(2,90,fs=fs,output='sos'),d['x'][prim(d)].astype(float)); a=d['ann']/FS; o=a.copy(); w=int(.08*fs); b=int(.12*fs)
    for n,t in enumerate(a):
        c=int(round(t*fs))
        if c-b<1 or c+b>=len(y)-1: continue
        s=abs(y[c-w:c+w+1]-np.median(y[c-b:c+b])); q=int(np.argmax(s))
        if 0<q<2*w: u,v,z=s[q-1:q+2]; den=u-2*v+z; o[n]=(c-w+q+(.5*(u-z)/den if abs(den)>1e-9 else 0))/fs
    np.save(f,o); return o
def white(uv,up,seed=3):
    if not uv: return np.zeros(1)
    w=resample_poly(np.random.default_rng(seed).normal(0,1,1<<18),up,1); return w/w.std()*uv*1e-3
def run9(D,p,up,uv=0.,seed=3,workers=3):
    """returns per record: tp fn fp, final-fire error vs dominant peak [ms], first-fire error"""
    nz=white(uv,up,seed); q=tuple(float(p[k]) for k in CK9)
    def j(d):
        a,b=sim9(d['x'][prim(d)],nz,1/(FS*up),q); r=score(b,d); k=d['ann']/FS>=SETTLE_S; ok=r[4]>=0; m=np.where(b>=SETTLE_S)[0][r[4][ok]]; z=domref(d,up)[k][ok]
        return r[0],r[1],r[2],(b[m]-z)*1e3,(a[m]-z)*1e3
    with ThreadPoolExecutor(workers) as ex: return list(ex.map(j,D))
def line(R,L=None):
    t=np.sum([r[:3] for r in R],0); e=np.concatenate([r[3] for r in R]); m=np.median(e) if L is None else L; z=abs(e-m)
    return 'Se %.2f PPV %.2f lag %.2f w1 %.1f w2.8 %.1f P95 %.2f'%(*summary(*t),m,(z<=1).mean()*100,(z<=2.8).mean()*100,np.percentile(z,95))
