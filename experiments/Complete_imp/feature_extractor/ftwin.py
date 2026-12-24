"""Behavioural twin of the feature extractor: MIT-BIH electrode signal -> front-end amplifier (gain, high-pass, low-pass) -> samples taken around each (ideal) R trigger. Units: volts at the electrode x1e3 = mV, time in s.
Only what a causal circuit can do: everything is known at the latest sample after R; nothing uses the next beat."""
import os,sys,numpy as np
from scipy.signal import lfilter,butter
HERE=os.path.dirname(os.path.abspath(__file__)); CL=os.path.join(HERE,'..','classifier_v2'); VAL=os.path.join(HERE,'..','validation'); sys.path[:0]=[CL,VAL]
import wfdb, generate_circuit_feature_cache as g
FS=360; UP=4; FU=FS*UP
def record(k):   # upsampled signal (cubic, 1440 Hz), beat times, labels
    f=os.path.join(HERE,'results','rec',f'{k}.npz')
    if not os.path.exists(f):
        os.makedirs(os.path.dirname(f),exist_ok=True); from scipy.interpolate import CubicSpline
        s=wfdb.rdrecord(f'{g.DATA}/{k}').p_signal; a=wfdb.rdann(f'{g.DATA}/{k}','atr'); v=[(i,g.aami_map[q]) for i,q in zip(a.sample,a.symbol) if i-g.WIN_L>=0 and i+g.WIN_R<len(s) and q in g.aami_map]
        n=np.arange(len(s)); S=np.stack([CubicSpline(n,s[:,c])(np.arange((len(s)-1)*UP+1)/UP) for c in (0,1)],1).astype('f4'); np.savez(f,s=S,r=np.array([i for i,_ in v]),y=np.array([q for _,q in v]))
    z=np.load(f); return z['s'].astype(float),z['r']/FS,z['y']
def hp(x,fc): a=np.exp(-2*np.pi*fc/FU); return lfilter([(1+a)/2,-(1+a)/2],[1,-a],x-x[:FU].mean())
def lp(x,fc): a=np.exp(-2*np.pi*fc/FU); return lfilter([1-a],[1,-a],x)
def amp(s,fhp=.563,flp=189.): return np.stack([lp(hp(s[:,c],fhp),flp) for c in (0,1)],1)
def features(k,alpha=.015,t6=.083,t7a=.014,t7b=.069,tr=0.,pw=('ideal',.131,.206),fhp=.563,ts=1.,extra=None):
    """rows: F1 F4 F2 F5 F6 F3 F7 F8 (classifier order). tr: trigger delay, ts: common error of all on-chip delays"""
    s,r,y=record(k); e=amp(s,fhp) if fhp else s; tt=np.arange(len(s))/FU; at=lambda t,x:np.interp(t,tt,x); r=r+tr; rr=np.diff(r); n=len(r); X=np.zeros((n,8)); a0,a1=e[:,0],e[:,1]
    ew=np.empty(n); ew[:]=np.nan; m=rr[0]
    for i in range(1,n): ew[i]=m; m+=alpha*(rr[i-1]-m)
    X[1:,0]=rr-ew[1:]; X[2:,2]=np.diff(rr); R0,R1=at(r,a0),at(r,a1); X[1:,5]=np.diff(R0); X[1:,1]=np.diff(R1); X[:,7]=R0; X[:,4]=at(r+t6*ts,a0); X[:,6]=at(r+t7a*ts,a0)-at(r+t7b*ts,a0)
    if pw[0]=='ideal': X[:,3]=at(r-pw[1],a0)-at(r-pw[2],a0)
    elif pw[0]=='gamma':   # cascade of n equal lags tau; feature = tap n1 - tap n2 at the trigger
        _,tau,n1,n2=pw; x=a0; T={0:x}
        for i in range(1,max(n1,n2)+1): x=lp(x,1/(2*np.pi*tau*ts)); T[i]=x
        X[:,3]=at(r,T[n1])-(at(r,T[n2]) if n2 else 0)
    elif pw[0]=='slot':   # analog memory: ECG kept in a ring of capacitors, one taken every d seconds, free running; the two slots nearest the wanted ages are used
        _,d,A,B=pw; ph=np.random.default_rng(int(k)).random(n)*d; X[:,3]=at(r-(A+ph-d/2),a0)-at(r-(B+ph-d/2),a0)
    elif pw[0]=='none': pass
    if extra: X=extra(X,k,r,e,at)
    return X[1:-1],y[1:-1]          # first and last beat have no complete set, as in the feature cache
def dataset(recs,**k):
    o=[features(q,**k) for q in recs]; return np.concatenate([a for a,_ in o]),np.concatenate([b for _,b in o]).astype('i8'),np.repeat([int(q) for q in recs],[len(b) for _,b in o])
def ranges(X):   # channel centre and half range so that 99 % of the beats fit (+10 %)
    lo,hi=np.percentile(X,[.5,99.5],0); c=(lo+hi)/2; h=(hi-lo)/2*1.1; c[1]=0; h[1]=np.percentile(abs(X[:,1]),99)*1.1; h[h==0]=1; return c,h
def prep(X,c,h): x=(X-c)/h*4; x[:,1]=2*np.minimum(abs(x[:,1]),4)-4; return np.clip(x,-4,4).astype('f4')
