"""write-and-verify programming of every formed cell of the classifier (weights_v2), PDK ReRAM equations + access-transistor curves from ngspice (tables.py) + 300 ohm of switches and wires.
sequence per cell: SET fully (1 us, gate 3.6 V), read, again with 4.0 V if it did not switch on, then RESET pulses (1 us) with a column voltage that rises in small steps, a read at 0.15 V / gate 1.8 V after each one, stop at the target; overshoot -> SET again and repeat with finer steps.
ASSUMED, not in the PDK model: cell-to-cell spread of the effective field KV (1 sigma), pulse-to-pulse spread of the filament speed KP (log-normal sigma), read error RN of the tester.
usage: prog.py corner [KV KP RN tolerance]  -> results/prog_<corner>_<KV>_<KP>.npz and one printed line"""
import sys,os,time; A=sys.argv[1:]; sys.argv=['x']; H_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H_,'..','classifier_v2'))
import numpy as np; from reram import K,DT,Tf
co=A[0]; KV,KP,RN,TOL=[float(v) for v in A[1:]]+[.05,.5,.01,.03][len(A)-1:]; RS=300.
T=np.load(f'{H_}/results/access_{co}.npz'); T0=np.load(f'{H_}/results/access_tt.npz'); kB=8.617333e-5
def dev(V,x): return K['Ik1']*np.exp(-(5-x)/DT)*np.sinh(np.clip(V/K['Vref'],-12,12))
def root(f,lo,hi,n):
    lo=np.full(n,float(lo)); hi=np.broadcast_to(hi,(n,)).astype(float).copy()
    for _ in range(30): m=(lo+hi)/2; p=f(m)>0; hi=np.where(p,m,hi); lo=np.where(p,lo,m)
    return (lo+hi)/2
def set_v(x,vg):      # source follower: row at 2.8 V
    X,Y=T[f'set_{vg}'],T[f'iset_{vg}']; I=lambda m:np.interp(m,X,Y); m=root(lambda m:dev(m-I(m)*RS,x)-I(m),0,2.8,len(x)); return m-I(m)*RS
def rst_v(x,vc,vg=3.3):      # column at vc, row at 0
    X,Y=T[f'rst_{vg}'],T[f'irst_{vg}']; I=lambda m:np.interp(m,X,Y); m=root(lambda m:I(m)-dev(vc-I(m)*RS-m,x),0,vc,len(x)); return -(vc-I(m)*RS-m)
def read(x,t=T): X,Y=t['rd'],t['ird']; I=lambda m:np.interp(m,X,Y); m=root(lambda m:dev(m-I(m)*RS,x)-I(m),0,.15,len(x)); return I(m)/.15
def pulse(x,volt,kv,kp,tp=1e-6):      # volt(x) -> voltage across the ReRAM; every cell with its own time step
    XG=np.linspace(3.3,4.9,801); VG=volt(XG); left=np.full(len(x),tp); E=np.zeros(len(x)); Imax=np.zeros(len(x))
    for _ in range(4000):
        a=left>1e-15
        if not a.any(): break
        V=np.interp(x,XG,VG); I=dev(V,x); TT=300+np.minimum(abs(V*I)*.23e-9/3.1825e-16,2000); g=(16.5-1.25*(5-x)**3)*.05*V*kv; r=1.5e11*kp*(np.exp((-1.501+g)/(kB*TT))-np.exp((-1.5-g)/(kB*TT))); r=np.where(((x>=4.9)&(r>0))|((x<=3.3)&(r<0)),0,r)
        dt=np.minimum(np.minimum(.01/np.maximum(abs(r),1e-9),tp/20),left); x=np.clip(x+r*dt,3.3,4.9); left=left-dt; E+=abs(V*I)*dt; Imax=np.maximum(Imax,abs(I))
    else: raise RuntimeError('pulse not finished')
    return x,E,Imax
if __name__=='__main__':
    w=time.time(); rng=np.random.default_rng(1); z=np.load(f'{H_}/../feature_extractor/results/weights_v2.npz'); G=np.concatenate([z[k].ravel() for k in ('gp','gn','g2')]).astype(float); G=G[G>5e-7]; n=len(G); RON=1.62e3
    tgt=read(Tf(G/(1-G*RON)),T0)      # read conductance the tester looks for: the one an ideal typical cell of this weight shows
    kv=1+rng.normal(0,KV,n); x=np.full(n,3.32); npul=np.zeros(n,int); nset=np.zeros(n,int); done=np.zeros(n,bool); fail=np.zeros(n,bool); vc=np.full(n,.7); step=np.full(n,.02); vlast=np.zeros(n); E=np.zeros(n); Im=np.zeros((2,n)); need=np.ones(n,bool); g=np.zeros(n); hard=np.zeros(n,bool)
    kp=lambda k:np.exp(rng.normal(0,KP,k)) if KP else np.ones(k)
    while not (done|fail).all():
        s=need&~done&~fail
        if s.any():
            for vg in (3.6,4.0):      # read after every SET: a cell that has not switched on is SET again with 4.0 V on the gate, and keeps that voltage
                i=np.flatnonzero(s&(hard==(vg>3.8)))
                if len(i): x[i],e,im=pulse(x[i],lambda q:set_v(q,vg),kv[i],kp(len(i))); E[i]+=e; Im[0,i]=np.maximum(Im[0,i],im); nset[i]+=1; npul[i]+=1
            on=read(x)*(1+rng.normal(0,RN,n))>np.maximum(50e-6,1.2*tgt); need[s&on]=False; hard|=s&~on
        r=np.flatnonzero(~done&~fail&~need)
        for v in np.unique(vc[r].round(4)):
            i=r[vc[r].round(4)==v]; x[i],e,im=pulse(x[i],lambda q:rst_v(q,v),kv[i],kp(len(i))); E[i]+=e; Im[1,i]=np.maximum(Im[1,i],im); npul[i]+=1
        g[r]=read(x[r])*(1+rng.normal(0,RN,len(r))); tol=np.maximum(TOL*tgt,.1e-6); ok=abs(g-tgt)<tol; done[r]|=ok[r]; vlast[r]=vc[r]; low=np.zeros(n,bool); low[r]=(g[r]<tgt[r])&~ok[r]; need|=low; vc[low]=np.maximum(.7,vc[low]-.15); step[low]=np.maximum(step[low]/2,.0025); hi=np.zeros(n,bool); hi[r]=~low[r]&~done[r]; vc[hi]+=step[hi]
        fail|=(nset>25)|(vc>2.6)
    e_=(read(x)-tgt)*1e6; q=lambda a,p:np.percentile(a,p)
    np.savez(f'{H_}/results/prog_{co}_{KV:g}_{KP:g}.npz',G=G,tgt=tgt,got=read(x),npul=npul,nset=nset,v=vlast,E=E,Im=Im,fail=fail)
    print(f'{co} spread {KV:g}/{KP:g}, read error {RN:g}, tolerance {TOL:g}: {n} cells, not reached {fail.sum()}, with 4.0 V gate {hard.sum()} | true error rms {np.sqrt((e_[~fail]**2).mean()):.3f} uS, relative rms {100*np.sqrt(((e_/tgt/1e6)[~fail]**2).mean()):.2f} %, worst {abs(e_[~fail]).max():.2f} uS | pulses median {np.median(npul):.0f}, 99 % {q(npul,99):.0f}, SETs median {np.median(nset):.0f} max {nset.max()} | last column voltage {vlast.min():.2f}..{vlast.max():.2f} V | peak current SET {Im[0].max()*1e6:.0f} RESET {Im[1].max()*1e6:.0f} uA | energy per cell median {np.median(E)*1e9:.2f} nJ, all {E.sum()*1e6:.2f} uJ | {time.time()-w:.0f} s')
