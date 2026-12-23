"""Size the transistor netlist from behavioural parameters, run it on ECG segments, score it."""
from ckt import *
import subprocess, re, json
NG=r'C:\Spice64\bin\ngspice_con.exe'; LIB=os.path.join(ROOT,'experiments','frontend_optimization','ngspice_frontend','sky130_minimal.lib.spice').replace('\\','/')
RUN=os.path.join(CACHE,'spice'); IU=30e-12; VSW=.616; PHI=.039
def sizing(p, **ov):
    # 4.76 and 1.17: attack/leak calibration against the behavioural node voltages (cmp_nodes.py, record 113)
    side=lambda C:round(math.sqrt(C*1e12/2e-3),1); Lfor=lambda I:round(20*IU/I,1)
    C1,C4,C5,Cd,C7,Ct=10e-12,30e-12,20e-12,4e-12,8e-12,2.7e-12
    I1=2*PHI*2*math.pi*p['f1']*C1; Ia=p['SR']*1e-3*C4; Il=p['LK']*1e-3*C4; Iv=2*PHI*C5/p['t3']; It=Ct*VSW/p['tto']; Ir=C7*VSW/p['refr']
    s=dict(WC1=side(C1),L1=Lfor(I1),WC2=side(IU*p['t2']/(2*PHI)),WF=round(24*math.exp(p['F']*1e-3/PHI),1),LA=10,WA=round(4.76*.42*Ia/(2*IU),2),LK1=round(1.17*Lfor(Il)/3,1),
      WC4=side(C4),LV=Lfor(Iv),LP=Lfor(Iv*p['k0']),WC5=side(C5),WCD=side(Cd),LFB=37.5,LT=Lfor(It),WCT=side(Ct),LR=Lfor(Ir),WC7=side(C7)); s.update(ov); assert max(v for k,v in s.items() if k[0]=='L')<=100,s; return s
COSIM='''* ---- 8. logic (event-driven equivalent of the gates in rpeak_detector_v8.spice; ct timer stays transistor-level)
.model adc adc_bridge(in_low=@LO in_high=@HI rise_delay=1e-8 fall_delay=1e-8)
.model dac dac_bridge(out_low=0 out_high=0.9 t_rise=2e-6 t_fall=2e-6)
.model gi d_inverter(rise_delay=1e-8 fall_delay=1e-8)
.model ga d_and(rise_delay=1e-8 fall_delay=1e-8)
.model go d_or(rise_delay=1e-8 fall_delay=1e-8)
.model gx d_xor(rise_delay=1e-8 fall_delay=1e-8)
.model gn d_nand(rise_delay=1e-8 fall_delay=1e-8)
.model lat d_dlatch(data_delay=1e-8 enable_delay=1e-8 set_delay=1e-8 reset_delay=1e-8 ic=0)
.model srl d_srlatch(sr_delay=1e-8 enable_delay=1e-8 set_delay=1e-8 reset_delay=1e-8 ic=0)
.model pd d_pulldown
.model pu d_pullup
Aa1 [gate sp refr rst to] [dg dsp drf drs dto] adc
Ag0 z0 pd
Ag1 z1 pu
Ag2 drf drfb gi
Ag3 drs drsb gi
Ag4 [dg drfb drsb] dset ga
Al1 dset drs z1 z0 z0 darm darmb srl
Al2 dsp darmb z0 z0 dsl dslb lat
Ag5 [dsp dsl] dchg gx
Ag6 [dchg dto] dgo go
Ag7 [dgo darm] dfb gn
Ag8 dfb df gi
Aa2 [darm dfb df] [arm fireb fire] dac
XPt ct arm vdd vdd sky130_fd_pr__pfet_01v8 L=0.5 W=2 nf=1
XTt ct vb ctx vss sky130_fd_pr__nfet_01v8 L=@LT@ W=0.42 nf=1
XSt ctx arm vss vss sky130_fd_pr__nfet_01v8 L=0.5 W=1 nf=1
XC10 ct vss sky130_fd_pr__cap_mim_m3_1 W=@WCT@ L=@WCT@
XI14 ct to vb vdd vss sinv
'''
def netlist(s,cosim=True):
    t=open(os.path.join(HERE,'spice','rpeak_detector_v8.spice')).read()
    if cosim: t=t[:t.index('* ---- 8.')]+COSIM+t[t.index('* ---- 9.'):]
    for k,v in s.items(): t=t.replace('@%s@'%k,str(v))
    assert '@' not in t.replace('@LO','').replace('@HI',''); return t
OUT='h p n e e0 ph vth s gate sp arm fire refr'.split()
def bench(name,t,vmv,s,tran=None,corner='tt',temp=37,vdd=.9,save=OUT,extra='',vref=.42,step='1m',net=None,iref=IU,cosim=True,cs=1e-15,tmo=1500,band=5e-5,tol='reltol=0.01 abstol=1e-13 vntol=1e-4 trtol=20'):
    """t [s], vmv [mV] at the detector input (after AFE)."""
    os.makedirs(RUN,exist_ok=True); open(os.path.join(RUN,'.spiceinit'),'w').write('set num_threads=1\n'); pts=np.c_[t,vmv*1e-3+.45]
    pw='\n'.join('+ '+' '.join('%.7g %.6g'%tuple(q) for q in pts[i:i+8]) for i in range(0,len(pts),8))
    f=os.path.join(RUN,name); ic=' '.join('v(%s)=%s'%(k,v) for k,v in dict(h=vref,p=vref,n=vref,s=vref,ph=.33,vth=.30,refr=0,**({} if cosim else dict(arm=0,fire=0))).items()); lib=LIB
    open(f+'.spice','w').write(f"""* {name}
.lib {lib} {corner}
.option scale=1.0u method=gear {tol} gmin=1e-15 itl4=100 cshunt={cs} temp={temp}
Vdd vdd 0 {vdd}
Vref vref 0 {vref}
Iref 0 vb {iref}
XMb vb vb 0 0 sky130_fd_pr__nfet_01v8 L=20 W=0.42 nf=1
Vecg ecg 0 pwl(
{pw} )
{(net or netlist(s,cosim)).replace('out_high=0.9','out_high=%g'%vdd).replace('in_low=@LO in_high=@HI','in_low=%g in_high=%g'%(vdd/2-band,vdd/2+band))}
Xdet ecg fire refr vref vb vdd 0 h p n e e0 ph vth s gate sp arm rpeak_detector_v8
.ic {ic}
{extra}
.tran {step} {tran or t[-1]:.6g} 0 {step} uic
.control
set wr_singlescale
set wr_vecnames
run
wrdata {name}.txt {' '.join('v(%s)'%k for k in save)} i(Vdd)
quit
.endc
.end
""")
    import time; t0=time.time()
    if os.path.exists(f+'.txt'): os.remove(f+'.txt')   # never score output left over from an earlier run
    try: r=subprocess.run([NG,'-b',name+'.spice'],capture_output=True,text=True,cwd=RUN,timeout=tmo); log=r.stdout+r.stderr
    except subprocess.TimeoutExpired as x: raise RuntimeError('STALLED '+name+' at '+(re.findall(r'Reference value :\s*(\S+)',(x.stdout or b'').decode(errors='ignore') if isinstance(x.stdout,bytes) else (x.stdout or '')) or ['?'])[-1]+' s')
    open(f+'.log','w').write(log)
    try: a=np.loadtxt(f+'.txt',skiprows=1)
    except Exception: raise RuntimeError(log[-1500:])
    o={'t':a[:,0]}; o.update({k:a[:,i+1] for i,k in enumerate(save+['idd'])}); o['wall']=time.time()-t0; o['log']=log
    q=o['refr'] if 'refr' in o else None
    if q is not None: q=q*.9/vdd; i=np.where((q[:-1]<.45)&(q[1:]>=.45))[0]; o['fires']=o['t'][i]+(.45-q[i])/(q[i+1]-q[i])*(o['t'][i+1]-o['t'][i])
    return o
def seg(d,t0,T,G,up=2):
    x=d['x'][prim(d)]; fs=FS*up; a,b=int(t0*fs),int((t0+T)*fs); return np.arange(b-a)/fs, x[a:b].astype(float)*G-float(np.median(x[a:b]))*G
