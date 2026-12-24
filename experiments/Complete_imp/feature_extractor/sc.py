"""Twin of the switched-capacitor feature extractor: fe9 amplifier model -> slew-limited high-pass -> samples and charge subtraction. Voltages in V relative to the common level Vcm (~0.30 V)."""
from amp import *
UT2=.0695           # 2 n kT/q of a subthreshold NFET pair at 37 C: OTA current = I tanh(v/UT2)
@njit(cache=True)
def hp2(o,dt,s,ut):   # coupling capacitor into a unity OTA: corner s/(2 pi ut) for small signals, at most s volts per second for large ones
    y=np.empty(len(o)); h=0.
    for i in range(len(o)):
        if i: h+=o[i]-o[i-1]
        h-=ut*np.arcsinh(np.sinh(h/ut)*np.exp(-s*dt/ut)) *0+ (s*dt*np.tanh(h/ut)); y[i]=h
    return y
@njit(cache=True)
def casc(x,dt,s,ut,n):   # n equal OTA followers, each slewing at most s V/s; tau = ut/s
    m=len(x); z=np.zeros(n); y=np.empty((n+1,m)); y[0]=x; sub=1
    for i in range(m):
        for _ in range(sub):
            u=x[i]
            for j in range(n): p=z[j]; z[j]+=s*dt/sub*np.tanh((u-p)/ut); u=z[j]
        for j in range(n): y[j+1,i]=z[j]
    return y
def frontend(k,fhp=.5,gf=.985,**a):   # both leads after amplifier, follower and second high-pass
    o=[]; 
    for l in (0,1):
        y,r=amplifier(k,l,**a); o.append(hp2(y*gf,1/FU,UT2*2*np.pi*fhp,UT2) if fhp else y*gf-np.median(y*gf)); o.append(r)
    return np.stack(o[::2],1),np.stack(o[1::2],1)
D=dict(fhp=.5,ts=1.,tr=.0015,alpha=1/16,eps=.1,epb=.1,mix=.03,k=.175,rrmax=2.0,cg=.95,tau=.025,pw=(6,9),d=.0238,w=.33)
_c={}
def fbase(k,fhp):   # amplifier outputs are kept on disk; the high-pass is recomputed
    f=f'{R_}/rec/amp_{k}.npz'
    if not os.path.exists(f): a=[amplifier(k,l) for l in (0,1)]; np.savez(f,o=np.stack([q[0] for q in a],1).astype('f4'),r=np.stack([q[1] for q in a],1))
    if (k,fhp) not in _c: o=np.load(f)['o'].astype(float)*.985; _c[k,fhp]=np.stack([hp2(o[:,l],1/FU,UT2*2*np.pi*fhp,UT2) for l in (0,1)],1)
    return _c[k,fhp]
def feats(k,raw=False,**kw):
    """F1 F4 F2 F5 F6 F3 F7 F8 as voltages. eps: share of the reset charge that lands on the held sample; mix: share of the old sample left on the RR hold capacitor; k: timer slope V/s; cg: capacitive divider of the floating plate"""
    p={**D,**kw}; _,r,y=record(k); e=fbase(k,p['fhp']); tt=np.arange(len(e))/FU; at=lambda t,x:np.interp(t,tt,x); R=r+p['tr']; n=len(R); a0,a1=e[:,0],e[:,1]; ts=p['ts']; X=np.zeros((n,8)); cg=p['cg']
    rr=np.diff(R); v=p['k']/ts*np.minimum(np.r_[rr[0],rr],p['rrmax']*ts); s0,s1=at(R,a0),at(R,a1)
    H=v[0]; E=v[0]; h0=h1=0.
    for i in range(n):
        new=(1-p['mix'])*v[i]+p['mix']*H; X[i,2]=cg*(new-H); X[i,0]=cg*(new-E); X[i,5]=cg*(s0[i]-h0); X[i,1]=cg*(s1[i]-h1)
        E+=p['alpha']*(new-E); H=new-p['eps']*(new-H); h0=s0[i]-p['epb']*(s0[i]-h0); h1=s1[i]-p['epb']*(s1[i]-h1)
    X[:,7]=s0; X[:,4]=at(r+.083*ts,a0); X[:,6]=cg*(at(r+.014*ts,a0)-at(r+.069*ts,a0))
    q=p['pw']
    if q=='ideal': X[:,3]=at(r-.131,a0)-at(r-.206,a0)
    elif q=='s25' or q=='s12': d={'s25':.025,'s12':.0125}[q]; ph=np.random.default_rng(int(k)).random(n)*d-d/2; X[:,3]=cg*(at(r-.131-ph,a0)-at(r-.206-ph,a0))
    elif q=='ring':   # 10 capacitors written one after another every d; read slots p-6 and p-9; the baseline line keeps a share w of its previous slots
        d=p['d']*ts; w=p['w']; a=np.random.default_rng(int(k)+p.get('seed',0)).random(n)*d; b=sum((1-w)*w**j*at(r-(8+j)*d-a,a0) for j in range(4))/(1-w**4); X[:,3]=cg*(at(r-5*d-a,a0)-b)
    elif q[0]=='dl': T=casc(a0,1/FU,UT2/(p['tau']*ts),UT2,q[1])[-1]; X[:,3]=cg*(at(r+.069*ts,T)-at(R,T))
    elif q: T=casc(a0,1/FU,UT2/(p['tau']*ts),UT2,max(q)); X[:,3]=cg*(at(R,T[q[0]])-(at(R,T[q[1]]) if q[1] else 0))
    return X[1:-1],y[1:-1]
def ds(recs,**k): o=[feats(q,**k) for q in recs]; return np.concatenate([a for a,_ in o]),np.concatenate([b for _,b in o]).astype('i8'),np.repeat([int(q) for q in recs],[len(b) for _,b in o])
V=dict(ring=dict(pw='ring'),ring5=dict(pw='ring',epb=.5),ring3=dict(pw='ring',epb=.3),rhp25=dict(pw='ring',fhp=.25),rhp1=dict(pw='ring',fhp=1.),rts9=dict(pw='ring',ts=.9),rts11=dict(pw='ring',ts=1.1),ideal=dict(pw='ideal'),s25=dict(pw='s25'),g25=dict(),hp1=dict(fhp=1.),hp25=dict(fhp=.25),**{f'dl{n}_{int(t*1e4)}':dict(pw=('dl',n),tau=t) for n,t in ((8,.025),(12,.0167),(16,.0125),(12,.015),(10,.018))},eb3=dict(epb=.3),eb5=dict(epb=.5))
if __name__=='__main__':
    nm='F1 F4 F2 F5 F6 F3 F7 F8'.split()
    if sys.argv[1]=='sat':
        for k in g.DS1:
            fbase(k,.5); z=np.load(f'{R_}/rec/amp_{k}.npz'); i=(record(k)[1]*FU).astype(int); i=i[i<len(z['o'])-300]; o=[]
            for l in (0,1): w=np.stack([z['o'][i+d,l] for d in range(-60,150,10)]); o.append(f"{(w.min(0)<.24).mean()*100:.1f}/{(w.max(0)>.78).mean()*100:.1f}/{np.stack([z['r'][i+d,l] for d in range(-60,150,10)]).max(0).mean()*100:.1f}")
            print(k,*o,end=' | ',flush=True)
    else:
        P,_,_=dataset(g.DS1,fhp=None); cp,hp_=ranges(P); P=np.clip(P,cp-hp_,cp+hp_)
        for t in sys.argv[1:]:
            X,y,_=ds(g.DS1,**V[t]); c,h=ranges(X); print(t,'rho',' '.join(f'{n} {np.corrcoef(np.clip(X[:,i],c[i]-h[i],c[i]+h[i]),P[:,i])[0,1]:.3f}' for i,n in enumerate(nm)),'| half range mV',(h*1e3).round(0),'centre',(c*1e3).round(0),flush=True)
