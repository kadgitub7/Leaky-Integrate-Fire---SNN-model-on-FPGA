"""Circuit-equation model of the v8 detector: every line is one subthreshold block. Voltages in mV about their local reference.
 G    AFE gain [mV/mV]         f1  HPF corner [Hz]     t2  rectifier-input pole [s]
 SR   peak-hold attack [mV/s]  F   leak target of PH = 2 x minimum threshold [mV]   LK peak-hold leak slew [mV/s]
 t3   threshold-averager time constant (one OTA) [s]   refr refractory [s]          t4 slope-path pole [s]
 tto  ARM timeout [s]: fire anyway if no slope reversal
 non-idealities: oc comparator offset, ol slope-comparator offset, on inverter offset, oh HPF offset [mV]; ns input noise [mV rms in 180 Hz band]"""
from full import *
CK=['G','f1','t2','SR','F','LK','t3','refr','t4','oc','ol','on','oh','phi','k0','tto']
C0=dict(G=125.,f1=7.,t2=.005,SR=2500.,F=30.,LK=25.,t3=.2,refr=.22,t4=.002,oc=0.,ol=0.,on=0.,oh=0.,phi=39.,k0=1.,tto=.08)
@njit(inline='always')
def th(z):
    if z>3: return 1.
    if z<-3: return -1.
    return z*(27+z*z)/(27+9*z*z)
@njit(cache=True,nogil=True,fastmath=True)
def sim(x,dt,p,noise):
    G,f1,t2,SR,F,LK,t3,refr,t4,oc,ol,on,oh,phi,k0,tto=p
    D=2*phi; a1=dt*2*math.pi*f1*D; a2=min(dt/t2,.9)*D; a3=dt/t3*D; a4=1-math.exp(-dt/t4)
    H=0.;P=0.;N=0.;ph=60.;V=40.;u0=x[0]*G;y=u0;last=-1e9;arm=False;tg=0.;sg=False;fire=[];gt=[];dp=0.
    for i in range(1,len(x)):
        t=i*dt; u=(x[i]+noise[i%len(noise)])*G; H+=u-u0-a1*th((H-oh)/D); u0=u
        P+=a2*th((H-P)/D); N+=a2*(th((on-H)/D)-th(N/D))
        if N>350: N=350.
        if N<-350: N=-350.
        d=abs(P-N)/phi; E=max(P,N)-.6931*phi
        if d<8: E+=phi*math.log1p(math.exp(-d))
        if E>ph: ph+=min(SR*dt,E-ph)
        ph-=LK*dt*th((ph-F)/D)
        ref=t-last<refr
        V+=a3*(k0*th((ph-V)/D)-(0. if ref else th(V/D)))
        y+=a4*(u-y); dn=u-y+ol; s=dn>0
        if not arm:
            if not ref and E+oc>V: arm=True;tg=t;sg=s
        elif s!=sg or t-tg>=tto:
            tf=t-dt*(1-abs(dp)/(abs(dp)+abs(dn)+1e-12)) if s!=sg else t; fire.append(tf);gt.append(tg);last=t;arm=False
        dp=dn
    return np.array(fire),np.array(gt)
NO=np.zeros(1,np.float32)
def evc(d,p,up,noise=NO,det=None):
    f,g=sim(d['x'][prim(d)],1/(FS*up),tuple(float(p[k]) for k in CK),noise)
    r=score(f,d); a=d['ann']/FS; ref=d['ref'][a>=SETTLE_S]; ok=r[4]>=0; ix=r[4][ok]; q=f>=SETTLE_S
    return r[0],r[1],r[2],(f[q][ix]-ref[ok])*1e3,(g[q][ix]-ref[ok])*1e3,r[3]*1e3
def own(R): 
    pr=np.concatenate([abs(r[3]-np.median(r[3])) for r in R if len(r[3])]); return '| own-record <=2.8ms %.1f%% P95 %.1f'%((pr<=2.8).mean()*100,np.percentile(pr,95))
