"""Behavioural (ODE-level) model of the v8 gate. Every operation maps to a gm-C / translinear block.
 per lead: LPF -> [slope + a*HPF amplitude] -> |.| ; leads summed as currents -> optional 1-pole smoother
 threshold = max(floor, k*PH) + T-guard;  PH: finite-rate attack, slow decay;  refractory blanks the gate"""
from rpk_common import *
import math
P0=dict(fl=25.,fh=1.,a=.3,g2=.5,ts=.004,k=.35,floor=.06,ta=.03,td=1.5,refr=.22,g=.3,tg=.12)
KEYS=list(P0)
LO=dict(fl=10,fh=.5,a=0,g2=0,ts=.0005,k=.1,floor=.01,ta=.003,td=.3,refr=.18,g=0,tg=.03)
HI=dict(fl=60,fh=8,a=1,g2=1.5,ts=.03,k=.8,floor=.3,ta=.5,td=10,refr=.32,g=3,tg=.5)
@njit(cache=True,nogil=True,fastmath=True)
def gate(x1,x2,dt,p):
    fl,fh,a,g2,ts,k,flo,ta,td,refr,g,tg=p
    al=1-math.exp(-2*math.pi*fl*dt); ah=1-math.exp(-2*math.pi*fh*dt); as_=1-math.exp(-dt/ts)
    aa=1-math.exp(-dt/ta); dd=math.exp(-dt/td); dg=math.exp(-dt/tg); c=.01/dt
    y1=b1=x1[0]; y2=b2=x2[0]; s=0.; ph=.2; tgd=0.; last=-1e9; out=[]
    for i in range(1,len(x1)):
        o1=y1; y1+=al*(x1[i]-y1); b1+=ah*(y1-b1); e=abs((y1-o1)*c+a*(y1-b1))
        if g2>0:
            o2=y2; y2+=al*(x2[i]-y2); b2+=ah*(y2-b2); e+=g2*abs((y2-o2)*c+a*(y2-b2))
        s+=as_*(e-s)
        if s>ph: ph+=aa*(s-ph)
        else: ph*=dd
        tgd*=dg
        th=max(flo,k*ph)+tgd
        if s>th and (i*dt-last)>refr:
            last=i*dt; out.append(last); tgd=g*k*ph
    return np.array(out)
def prim(d): return 0 if d['leads'][0]=='MLII' else 1
def run(D,p,ex,up,f=gate):
    v=tuple(float(p[q]) for q in KEYS)
    def j(d):
        i=prim(d); return score(f(d['x'][i],d['x'][1-i],1/(FS*up),v),d)
    return list(ex.map(j,D))
