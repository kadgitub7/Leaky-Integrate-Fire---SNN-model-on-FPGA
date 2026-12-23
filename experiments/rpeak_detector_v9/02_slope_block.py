"""Slope sensor alone, SKY130 transistors: feedback strength x comparator offset x bias current. Lag [ms] on clean pulses and real beats."""
from model9 import *; from spice_tools import *
import time
t0=netlist(sizing(P8),False); sub=t0[t0.index('.subckt ota5 '):t0.index('.subckt rpeak_detector_v8')]
OTAS='''.subckt otas inp inn out tail vdd vss
XM1 x inp tail vss sky130_fd_pr__nfet_01v8 L=12 W=24 nf=1
XM2 out inn tail vss sky130_fd_pr__nfet_01v8 L=12 W=24 nf=1
XM3 x x vdd vdd sky130_fd_pr__pfet_01v8 L=12 W=24 nf=1
XM4 out x vdd vdd sky130_fd_pr__pfet_01v8 L=12 W=24 nf=1
.ends
'''
def block(LFB,WCF,W10=6,W11=4,big='otas'):
    return f'''XC6 ecg d sky130_fd_pr__cap_mim_m3_1 W=44.7 L=44.7
XO10 vref d s t10 vdd vss otaf
XT13 t10 vb vss vss sky130_fd_pr__nfet_01v8 L=2 W={W10} nf=1
XO12 s vref d t12 vdd vss {big}
XT16 t12 vb vss vss sky130_fd_pr__nfet_01v8 L={LFB} W=0.42 nf=1
XC9 s d sky130_fd_pr__cap_mim_m3_1 W={WCF} L={WCF}
XMc1 s s d vss sky130_fd_pr__nfet_01v8 L=1 W=10 nf=1
XMc2 d d s vss sky130_fd_pr__nfet_01v8 L=1 W=10 nf=1
XO11 s vrc c2 t11 vdd vss {big}
XT14 t11 vb vss vss sky130_fd_pr__nfet_01v8 L=2 W={W11} nf=1
XI2 c2 s0 vb vdd vss sinv
XI2s s0 sn vdd vss smt
XI2i sn sp vdd vss inv
'''
def stim():
    up=8; fs=2880; t=np.arange(0,3.4,1/fs); v=np.zeros(len(t)); c=[.6+.4*i for i in range(7)]
    for a,x,y in zip([200,100,50,-50,-100,-200,150],c,[.01]*6+[.02]): v+=a*np.exp(-.5*((t-x)/y)**2)
    V=[v];R=[np.array(c)];n=len(t)
    for r in (106,109):
        d=load(r,up); a,w=seg(d,301.,2.,P8['G'],up); ramp=np.minimum(1,np.arange(len(w))/(.05*fs)); ramp*=ramp[::-1]; w=w*ramp
        q=domref(d,up)-301.; q=q[(q>.15)&(q<1.85)]; R.append(q+n/fs); V.append(w); n+=len(w)
    v=np.concatenate(V); return np.arange(len(v))/fs,v,R
def run_block(nm,blk,vos=0.,vdd=.9,corner='tt',temp=37,tmo=280):
    t,v,R=stim(); f=os.path.join(RUN,nm); pts=np.c_[t,v*1e-3+.45]; os.makedirs(RUN,exist_ok=True)
    pw='\n'.join('+ '+' '.join('%.7g %.7g'%tuple(q) for q in pts[i:i+8]) for i in range(0,len(pts),8))
    open(f+'.spice','w').write(f"""* {nm}
.lib {LIB} {corner}
.option scale=1.0u method=gear reltol=0.01 abstol=1e-13 vntol=1e-4 trtol=20 gmin=1e-15 itl4=100 cshunt=1e-15 temp={temp}
Vdd vdd 0 {vdd}
Vss vss 0 0
Vref vref 0 .42
Vrc vrc vref {vos*1e-3}
Iref 0 vb 30e-12
XMb vb vb 0 0 sky130_fd_pr__nfet_01v8 L=20 W=0.42 nf=1
Vecg ecg 0 pwl(
{pw} )
{sub}{OTAS}{blk}
.ic v(d)=.42 v(s)=.42
.tran .25m {t[-1]:.6g} 0 .25m uic
.control
set wr_singlescale
run
wrdata {nm}.txt v(s) v(sp) i(Vdd)
quit
.endc
.end
""")
    if os.path.exists(f+'.txt'): os.remove(f+'.txt')
    try: subprocess.run([NG,'-b',nm+'.spice'],capture_output=True,cwd=RUN,timeout=tmo)
    except subprocess.TimeoutExpired: return None
    o=np.loadtxt(f+'.txt'); T=o[:,0]; e=T[1:][np.diff((o[:,2]>vdd/2).astype(int))!=0]; q=T>.4
    return [np.array([1e3*(e[np.argmin(abs(e-x-.0015))]-x) for x in r]).round(2) for r in R],-np.trapezoid(o[q,3],T[q])/(T[-1]-.4)*vdd*1e12
if __name__=='__main__':
    C=[('v8',37.5,10,6,4,'otaf'),('L20',20,19.6,6,4,'otas'),('L13',13,24.3,6,4,'otas'),('L9',9.4,28.6,6,4,'otas'),('L13 half',13,24.3,3,2,'otas')]
    J=[(c,v) for c in C for v in (0,2,-2)]
    def go(a): c,v=a; return a,run_block('b2_%s_%d'%(c[0].replace(' ','_'),v),block(*c[1:]),v)
    with ThreadPoolExecutor(7) as ex:
        for (c,v),r in ex.map(go,J):
            print('%-9s Vos %+d mV'%(c[0],v),'timeout' if r is None else 'P %.0f pW | pulses %s | 106 %s | 109 %s'%(r[1],*[x.tolist() for x in r[0]]),flush=True)
