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
def hp3(o,dt,s,ut,g,off,start=0.):   # as built: 6 pF into the unity OTA (fit to transistor runs: 0.06-0.36 mV rms)
    y=np.empty(len(o)); h=off+start
    for i in range(len(o)):
        if i: h+=g*(o[i]-o[i-1])
        h-=s*dt*np.tanh((h-off)/ut); y[i]=h
    return y
@njit(cache=True)
def fol(h,dt,s,vt):         # follower with capacitive load: exponential device pulls up, constant current pulls down
    a=np.exp(-s*dt/vt); z=np.exp(h[0]/vt); y=np.empty(len(h))
    for i in range(len(h)): x=np.exp(h[i]/vt); z=x+(z-x)*a; y[i]=vt*np.log(z)
    return y
@njit(cache=True)
def fol2(h,dt,s0,s1,vt,busy):   # same, but the hold capacitor is off the follower while a beat is being processed, so it is faster then
    a0,a1=np.exp(-s0*dt/vt),np.exp(-s1*dt/vt); z=np.exp(h[0]/vt); y=np.empty(len(h))
    for i in range(len(h)): x=np.exp(h[i]/vt); z=x+(z-x)*(a1 if busy[i] else a0); y[i]=vt*np.log(z)
    return y
def busy_(k,n): b=np.zeros(n,np.uint8); [b.__setitem__(slice(int(r*FU),int((r+.084)*FU)),1) for r in record(k)[1]]; return b
FOL=((22.4,37.1,.0575,.981,.0004),(137.,577.,.158,.979,.0002))      # per lead: slew V/s idle, slew V/s busy, n.Vt, gain, offset V: fitfol.py, 1.4 and 0.4 mV rms against transistor runs
def final(k,f2=0.,hs=.652,g=.9894):
    fbase0(k,1.4); o=np.load(f'{R_}/rec/amp_{k}.npz')['o'].astype(float)*np.array([.985,1.]); b=busy_(k,len(o)); q=[]
    for l in (0,1): s0,s1,v,gn,of=FOL[l]; q.append(gn*fol2(hp3(o[:,l],1/FU,hs,.0742,g,0.),1/FU,s0,s1,v,b)+of)
    return np.stack(q,1)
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
HS=[.652]
FIN=dict(fhp='final',f2=0.,k=.178,d=.0237,w=1/3,t=(.01434,.0680,.0823),tr=3e-5,cg=1.)
D=dict(t=(.014,.069,.083),fhp=1.4,f2=0,ts=1.,tr=.0003,k=.175,rrmax=4.,cg=.95,tau=.025,pw='ring',d=.0238,w=.33,cr=60.,ch=8.,cd=1.,ce=30.,ct=6.,cm=1.)
_c={}
def fbase(k,fhp,f2=0):
    if fhp=='final':
        if HS[0]!=_c.get('hs',HS[0]): _c.clear()
        _c['hs']=HS[0]
        if ('F',k,f2) not in _c: _c['F',k,f2]=final(k,f2,HS[0])
        return _c['F',k,f2]
    return fbase0(k,fhp,f2)
def fbase0(k,fhp,f2=0):   # f2: extra low-pass of lead 1 (its smaller amplifier)
    if f2:
        if (k,fhp,f2) not in _c: fbase(k,fhp); o=np.load(f'{R_}/rec/amp_{k}.npz')['o'].astype(float)*.985; _c[k,fhp,f2]=np.stack([_c[k,fhp][:,0],hp2(lp(o[:,1],f2),1/FU,UT2*2*np.pi*fhp,UT2)],1)
        return _c[k,fhp,f2]
    # amplifier outputs are kept on disk; the high-pass is recomputed
    f=f'{R_}/rec/amp_{k}.npz'
    if not os.path.exists(f): a=[amplifier(k,l) for l in (0,1)]; np.savez(f,o=np.stack([q[0] for q in a],1).astype('f4'),r=np.stack([q[1] for q in a],1))
    if (k,fhp) not in _c: o=np.load(f)['o'].astype(float)*.985; _c[k,fhp]=np.stack([hp2(o[:,l],1/FU,UT2*2*np.pi*fhp,UT2) for l in (0,1)],1)
    return _c[k,fhp]
ST=[]   # state of the memories (rr, em, m0, m1) just before every beat of the last record that was run
def feats(q_,raw=False,**kw):
    """F1 F4 F2 F5 F6 F3 F7 F8 as voltages. eps: share of the reset charge that lands on the held sample; mix: share of the old sample left on the RR hold capacitor; k: timer slope V/s; cg: capacitive divider of the floating plate"""
    p={**D,**kw}; HS[0]=p.get('hs',.652); _,r,y=record(q_); e=fbase(q_,p['fhp'],p['f2']); tt=np.arange(len(e))/FU; at=lambda t,x:np.interp(t,tt,x); R=r+p['tr']; n=len(R); a0,a1=e[:,0],e[:,1]; ts=p['ts']; X=np.zeros((n,8)); cg=p['cg']
    rr=np.diff(R); v=p['k']/ts*np.minimum(np.r_[rr[0],rr],p['rrmax']*ts); PH=np.random.default_rng(int(q_)+p.get('seed',0)).random(n); s0,s1=at(R,a0),at(R,a1); a_=PH*p['d']*ts; s0=s0+p.get('kick',0.)*(at(r-a_-9*p['d']*ts,a0)-s0)*np.exp(-a_/1.3e-3); H=E=v[0]; m=[0.,0.]; cr,ch,cd,ce,ct,cm=(p[q] for q in ('cr','ch','cd','ce','ct','cm'))
    ST.clear()
    for i in range(n):   # exact charge balance of the switched capacitors (pF)
        ST.append((H,E,m[0],m[1])); new=(cr*v[i]+ch*H)/(cr+ch); X[i,2]=cg*(new-H); X[i,0]=cg*(new-E); H=new-cd*(X[i,2]+2*X[i,0])/(ch+3*cd); E=(ce*E+2*cd*H)/(ce+2*cd)
        for j,q,s in ((0,5,s0),(1,1,s1)): X[i,q]=cg*(s[i]-m[j]); h=s[i]-cd*X[i,q]/(ct+cd); m[j]=((ct+cd)*h+cm*m[j])/(ct+cd+cm)
    X[:,7]=s0; X[:,4]=at(r+p['t'][2]*ts,a0); X[:,6]=cg*(at(r+p['t'][1]*ts,a0)-at(r+p['t'][0]*ts,a0))   # as built: later minus earlier
    q=p['pw']
    if q=='ideal': X[:,3]=at(r-.131,a0)-at(r-.206,a0)
    elif q=='s25' or q=='s12': d={'s25':.025,'s12':.0125}[q]; ph=np.random.default_rng(int(q_)).random(n)*d-d/2; X[:,3]=cg*(at(r-.131-ph,a0)-at(r-.206-ph,a0))
    elif q=='ring':   # 10 capacitors written one after another every d; read slots p-6 and p-9; the baseline line keeps a share w of its previous slots
        d=p['d']*ts; w=p['w']; a=PH*d; b=sum((1-w)*w**j*at(r-(8+j)*d-a,a0) for j in range(4))/(1-w**4); X[:,3]=cg*(at(r-5*d-a,a0)-b)
    elif q[0]=='dl': T=casc(a0,1/FU,UT2/(p['tau']*ts),UT2,q[1])[-1]; X[:,3]=cg*(at(r+.069*ts,T)-at(R,T))
    elif q: T=casc(a0,1/FU,UT2/(p['tau']*ts),UT2,max(q)); X[:,3]=cg*(at(R,T[q[0]])-(at(R,T[q[1]]) if q[1] else 0))
    return X[1:-1],y[1:-1]
def ds(recs,**k): o=[feats(q,**k) for q in recs]; return np.concatenate([a for a,_ in o]),np.concatenate([b for _,b in o]).astype('i8'),np.repeat([int(q) for q in recs],[len(b) for _,b in o])
V=dict(fin=FIN,ckt={},f30=dict(f2=30.),f60=dict(f2=60.),ts9=dict(ts=.9),ts11=dict(ts=1.1),al8=dict(ce=14.),al24=dict(ce=46.),fh15=dict(fhp=1.5),fh2=dict(fhp=2.))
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
