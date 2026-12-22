"""v8 behavioural model (single lead).
 GATE : H=HPF(x,fl); E=LPF(|H + a*lowband|,ts); open when E > max(floor,k*PH)+Tguard
 LOCAL: A=HPF(LPF(x,ff),fhf). fire when |A| starts falling AND |A|>eta*PA  (qualified peak)
        or |A| has fallen by d2 of its own max since gate (fallback for weak beats)
 PA   : finite-rate peak hold of |A|, attack enabled only while gate open or <80 ms after fire (so T waves never load it)"""
from full import *
KEYS=['fl','fh','a','ts','k','floor','ta','td','refr','g','tg','ff','fhf','h','eta','d2','tam','tdm']
P0=dict(fl=8.,fh=.94,a=.0,ts=.0046,k=.62,floor=.105,ta=.0254,td=2.2,refr=.2,g=2.,tg=.15,ff=83.,fhf=1.,h=.0062,eta=.75,d2=.4,tam=.02,tdm=5.)
LO=dict(fl=4,fh=.3,a=.0,ts=.0005,k=.15,floor=.02,ta=.003,td=.4,refr=.18,g=0.01,tg=.03,ff=35,fhf=.3,h=.002,eta=.05,d2=.05,tam=.004,tdm=.8)
HI=dict(fl=40,fh=8,a=1,ts=.02,k=.9,floor=.4,ta=.5,td=10,refr=.33,g=4,tg=.5,ff=110,fhf=5,h=.1,eta=.95,d2=.95,tam=.2,tdm=20)
@njit(cache=True,nogil=True,fastmath=True)
def detect8(x,dt,p):
    fl,fh,a,ts,k,flo,ta,td,refr,g,tg,ff,fhf,h,eta,d2,tam,tdm=p
    f1=lambda f:1-math.exp(-2*math.pi*f*dt)
    al=f1(fl);ah=f1(fh);af=f1(ff);ahf=f1(fhf);as_=1-math.exp(-dt/ts);am_=1-math.exp(-dt/tam);dm=math.exp(-dt/tdm)
    aa=1-math.exp(-dt/ta);dd=math.exp(-dt/td);dg=math.exp(-dt/tg);c=.01/dt;kh=2*math.pi*fl*.01
    y=b=yf=bf=x[0];s=0.;ph=.2;tgd=0.;last=-1e9;tg0=-1.;pa=0.;lm=0.;fire=[];gt=[]
    for i in range(1,len(x)):
        t=i*dt; y+=al*(x[i]-y); b+=ah*(y-b); s+=as_*(abs(kh*(x[i]-y)+a*(y-b))-s)
        o=yf; yf+=af*(x[i]-yf); bf+=ahf*(yf-bf); sl=(yf-o)*c; A=yf-bf; mA=abs(A)
        if s>ph: ph+=aa*(s-ph)
        else: ph*=dd
        tgd*=dg
        if tg0<0 and t-last>refr and s>max(flo,k*ph)+tgd: tg0=t; lm=0.
        if (tg0>=0 or t-last<.08) and mA>pa: pa+=am_*(mA-pa)
        else: pa*=dm
        if tg0>=0:
            lm=max(lm,mA); falling=sl*A<0 and abs(sl)>h
            if falling and (mA>eta*pa or mA<(1-d2)*lm):
                fire.append(t);gt.append(tg0);last=t;tg0=-1.;tgd=g*k*ph
            elif t-tg0>.15: tg0=-1.
    return np.array(fire),np.array(gt)
def ev8(d,p,up):
    f,g=detect8(d['x'][prim(d)],1/(FS*up),tuple(float(p[k]) for k in KEYS))
    r=score(f,d); a=d['ann']/FS; ref=d['ref'][a>=SETTLE_S]; ok=r[4]>=0; ix=r[4][ok]; q=f>=SETTLE_S
    return r[0],r[1],r[2],(f[q][ix]-ref[ok])*1e3,(g[q][ix]-ref[ok])*1e3,r[3]*1e3
