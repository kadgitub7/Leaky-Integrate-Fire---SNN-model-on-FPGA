"""Generate spice/rpeak_detector_v9.spice (all-transistor) and a mixed-signal version from the v8 gate path + new v9 blocks."""
from model9 import *; from spice_tools import *
N='sky130_fd_pr__nfet_01v8'; C='sky130_fd_pr__cap_mim_m3_1'; PF='sky130_fd_pr__pfet_01v8'
D9=dict(WCF=31.6,LR9=2,WR9=5.3,W10=3,W11=2,LW=22,LQ=80,WCW=31.6,LH=88,WC2=22)   # WC2: +h/-h smoothing caps
EXTRA=f'''* re-trigger comparator: inn device weaker (10 vs 16) = built-in margin n.Vt.ln(1.6) ~ 16 mV
.subckt ota5m inp inn out tail vdd vss
XM1 x inp tail vss {N} L=12 W=16 nf=1
XM2 out inn tail vss {N} L=12 W=10 nf=1
XM3 x x vdd vdd {PF} L=6 W=24 nf=1
XM4 out x vdd vdd {PF} L=6 W=24 nf=1
.ends
* slope comparator pair: small on purpose, auto-zero removes its offset and small gates disturb the hold cap less
.subckt otaz inp inn out tail vdd vss
XM1 x inp tail vss {N} L=4 W=4 nf=1
XM2 out inn tail vss {N} L=4 W=4 nf=1
XM3 x x vdd vdd {PF} L=4 W=20 nf=1
XM4 out x vdd vdd {PF} L=4 W=20 nf=1
.ends
* slope amplifier: wide PMOS loads keep headroom at VDD - 10%
.subckt otal inp inn out tail vdd vss
XM1 x inp tail vss {N} L=6 W=8 nf=1
XM2 out inn tail vss {N} L=6 W=8 nf=1
XM3 x x vdd vdd {PF} L=1.5 W=24 nf=1
XM4 out x vdd vdd {PF} L=1.5 W=24 nf=1
.ends
* comparator buffer whose trip point sits at the auto-zero output level (~0.42 V)
.subckt sinvz a y vb vdd vss
XMp y a vdd vdd {PF} L=0.5 W=4 nf=1
XMn y a t vss {N} L=0.5 W=1 nf=1
XMt t vb vss vss {N} L=4 W=2 nf=1
.ends
* vref = one NFET Vgs at very low W/L (tracks the OTA pairs); vg = vref + Vgs biases the NFET resistor of the slope sensor
.subckt bias9 vb vref vg vdd vss
XT1 pb vb vss vss {N} L=20 W=0.42 nf=1
XP1 pb pb vdd vdd {PF} L=20 W=0.42 nf=1
XP2 vg pb vdd vdd {PF} L=20 W=0.42 nf=1
XR vg vg vref vss {N} L=2 W=4 nf=1
XV1 vref vref v1 vss {N} L=@LVR@ W=0.42 nf=1
XV2 v1 vref v2 vss {N} L=@LVR@ W=0.42 nf=1
XV3 v2 vref v3 vss {N} L=@LVR@ W=0.42 nf=1
XV4 v3 vref v4 vss {N} L=@LVR@ W=0.42 nf=1
XV5 v4 vref vss vss {N} L=@LVR@ W=0.42 nf=1
XC1 vref vss {C} W=31.6 L=31.6
XC2 vg vss {C} W=31.6 L=31.6
* 20 pF holds the shared bias line still: logic edges otherwise kick it 2-3 mV, which shows up as 5-10 mV steps on s and d
XC3 vb vss {C} W=100 L=100
.ends
'''
SLOPE=f'''* ---- 7. slope sensor: Cd into virtual ground d; feedback = one subthreshold NFET as resistor (no mirror pole, no offset) + Cf
*         comparator auto-zeroes its offset on C11 while az is high (refractory, after the re-trigger window)
XC6 d ecg {C} W=44.7 L=44.7
XO10 vref d s t10 vdd vss otal
XT13 t10 vb vss vss {N} L=2 W=@W10@ nf=1
XMr s vg d vss {N} L=@LR9@ W=@WR9@ nf=1
XMc1 s s d vss {N} L=1 W=10 nf=1
XC9 d s {C} W=@WCF@ L=@WCF@
XS2 s azdb sm vss {N} L=0.5 W=2 nf=1
XS3 d azd sm vss {N} L=0.5 W=2 nf=1
* T-switch: the middle node is parked at vref, so the hold cap sees no drain bias and does not droop between beats;
*         XS4b in an isolated p-well at vref (deep n-well): removes the ~10 fA junction leakage that would cost 2 mV/s
XS4a c2 az cm vss {N} L=0.5 W=0.42 nf=1
XS4b cm az cz vref {N} L=0.5 W=0.42 nf=1
XS8 cm azb vref vss {N} L=0.5 W=0.42 nf=1
XC11 cz vss {C} W=50 L=50
XO11 sm cz c2 t11 vdd vss otaz
XT14 t11 vb vss vss {N} L=2 W=@W11@ nf=1
XI2 c2 s0 vb vdd vss sinvz
XI2s s0 sn vdd vss smt
XI2i sn sp vdd vss inv
'''
AMP=f'''* ---- 10. re-trigger path: wide-band amplitude |w|, held at each FIRE; a larger peak inside the window re-arms the latch
XC12 w ecg {C} W=70.7 L=70.7
XO14 vref w w t14 vdd vss ota5h
XT17 t14 vb t14b vss {N} L=@LH@ W=0.42 nf=1
XT17b t14b vb t14c vss {N} L=@LH@ W=0.42 nf=1
XT17c t14c vb t14d vss {N} L=@LH@ W=0.42 nf=1
XT17d t14d vb vss vss {N} L=@LH@ W=0.42 nf=1
* between beats (en low) an extra tail leg raises the high-pass from 0.35 to ~2 Hz, so wander and electrode jumps die out before the next beat
XT23 t14 vb t14x vss {N} L=@LQ@ W=0.42 nf=1
XS9 t14x enb vss vss {N} L=0.5 W=0.42 nf=1
XI29 en enb vdd vss inv
XO15 vref w wn t15 vdd vss ota5h
XT18 t15 vb vss vss {N} L=10 W=0.42 nf=1
XO16 vref wn wn t16 vdd vss ota5h
XT19 t16 vb vss vss {N} L=10 W=0.42 nf=1
XM8a vdd w ew ew {N} L=12 W=12 nf=1
XM8b vdd wn ew ew {N} L=12 W=12 nf=1
XT20 ew vb vss vss {N} L=5 W=0.42 nf=1
XS5 ew smp q vss {N} L=0.5 W=3 nf=1
XC13 q vss {C} W=22.4 L=22.4
XO13 q ew c3 t13 vdd vss ota5m
XT21 t13 vb t13b vss {N} L=4 W=1 nf=1
XS6 t13b en vss vss {N} L=0.5 W=1 nf=1
XS7 c3 en vdd vdd {PF} L=0.5 W=1 nf=1
XI26g gate gb vdd vss inv
XI27 win wb vdd vss inv
XN10 gb wb en vdd vss nand2
XI20 c3 k0 vb vdd vss sinv
XI20s k0 kn vdd vss smt
XI20i kn rw vdd vss inv
'''
TIM=f'''* ---- 9. timers: refractory (C7) and re-trigger window (C14) both recharge at every FIRE; ARM reset ~1 ms after FIRE
XPc cr fireb vdd vdd {PF} L=0.5 W=4 nf=1
XT15 cr vb vss vss {N} L=@LR@ W=0.42 nf=1
XC7 cr vss {C} W=@WC7@ L=@WC7@
XI8 cr r1 vb vdd vss sinv
XI9 r1 refr vdd vss smt
XI10 refr refrb vdd vss inv
XPw cw fireb vdd vdd {PF} L=0.5 W=2 nf=1
XT22 cw vb vss vss {N} L=@LW@ W=0.42 nf=1
XC14 cw vss {C} W=@WCW@ L=@WCW@
XI21 cw w1 vb vdd vss sinv
XI21s w1 win vdd vss smt
XI12 fire r3 vb vdd vss sinv
XC8 r3 vss {C} W=32 L=32
XI13 r3 rs vdd vss smt
XI28 rs rsb vdd vss inv
* a re-armed latch stays armed only while the amplitude still exceeds the held peak (rw); otherwise it is cleared
XN12 rw fire nk vdd vss nor2
XN13 refr nk clrb vdd vss nand2
XN11 rsb clrb rst vdd vss nand2
XN8 refrb win az vdd vss nor2
XI24 az azb vdd vss inv
XI25 azb azd vdd vss inv
XI26 azd azdb vdd vss inv
XN9 win fireb smp vdd vss nand2
'''
AREA=f'''* enlarged matched OTAs (offset, not speed, limits yield): x2 gate comparator, x4 averager, x4 h/p/n followers
.subckt ota5c inp inn out tail vdd vss
XM1 x inp tail vss {N} L=8.5 W=34 nf=1
XM2 out inn tail vss {N} L=8.5 W=34 nf=1
XM3 x x vdd vdd {PF} L=8.5 W=34 nf=1
XM4 out x vdd vdd {PF} L=8.5 W=34 nf=1
.ends
.subckt ota5v inp inn out tail vdd vss
XM1 x inp tail vss {N} L=24 W=24 nf=1
XM2 out inn tail vss {N} L=24 W=24 nf=1
XM3 x x vdd vdd {PF} L=12 W=48 nf=1
XM4 out x vdd vdd {PF} L=12 W=48 nf=1
.ends
.subckt ota5g inp inn out tail vdd vss
XM1 x inp tail vss {N} L=40 W=10 nf=1
XM2 out inn tail vss {N} L=40 W=10 nf=1
XM3 x x vdd vdd {PF} L=8 W=40 nf=1
XM4 out x vdd vdd {PF} L=8 W=40 nf=1
.ends
'''
def enlarge(t):
    L=[]
    for l in t.split('\n'):
        w=l.split()
        if l.startswith(('XO1 ','XO2 ','XO3 ','XO4 ')): l=l.replace('ota5h','ota5g')
        elif l.startswith(('XO7 ','XO8 ')): l=l.replace(' ota5',' ota5v')
        elif l.startswith('XO9 '): l=l.replace(' ota5',' ota5c')
        elif l.startswith(('XM5a','XM5b','XM6a','XM6b')): l=l.replace('W=12','W=24')
        elif l.startswith('XM7a'): l=re.sub(r'W=([\d.]+)',lambda m:'W=%.1f'%(2*float(m[1])),l)
        L.append(l)
    return '\n'.join(L)
def netlist9(cosim=True,**ov):
    s={**sizing(P8),**D9,'LVR':100,**ov}; t=open(os.path.join(V8,'spice','rpeak_detector_v8.spice')).read()
    head=t[:t.index('.subckt rpeak_detector_v8')]; body=t[t.index('* ---- 1.'):t.index('* ---- 7.')]; logic=t[t.index('* ---- 8.'):t.index('* ---- 9.')]
    head='* R-PEAK DETECTOR V9 - SKY130, VDD = 0.9 V, subthreshold, .option scale=1.0u. Generated by build9.py; see DESIGN.md\n'+head[head.index('* matched OTA'):]
    a='XN1 gateb refr set vdd vss nor2\n'; assert a in logic
    logic=logic.replace('XI3 gate gateb vdd vss inv\n','').replace(a,'XN1 gate refrb sa vdd vss nand2\nXN6 rw win sb vdd vss nand2\nXN7 sa sb set vdd vss nand2\n')
    if cosim:
        c=COSIM.replace('[gate sp refr rst to] [dg dsp drf drs dto]','[gate sp refr rst to rw win] [dg dsp drf drs dto drw dwin]').replace('Ag4 [dg drfb drsb] dset ga','Ag4 [dg drfb drsb] dsa ga\nAg9 [drw dwin drsb] dsb ga\nAg10 [dsa dsb] dset go'); assert 'Ag9' in c and 'drw' in c; logic=c
    for k,v in s.items(): body=body.replace('@%s@'%k,str(v))   # sizes first: enlarge() must see numbers, not @WF@
    assert body.count('XC1 ecg h ')==1; body=body.replace('XC1 ecg h ','XC1 h ecg ')   # top plate on the high-impedance node (see top9.py)
    body=enlarge(body); W=lambda n:float(re.search(r'^%s .*?W=([\d.]+)'%n,body,re.M)[1])
    # rectifier legs 4x, gate comparator ~3.5x (its pair is short and wide: the rectifier level is now ~0.27 V): at 30 pA the wide matched followers left a 4.4 ms pole on e (+1.9 ms in the comparator), so the gate
    # opened after the peak of small, narrow beats and FIRE slipped to the next turning point
    for a,b in (('XT5 e vb vss vss %s L=20 '%N,'L=5 '),('XT6 e0 vb vss vss %s L=20 '%N,'L=5 '),('XT7 ef vb vss vss %s L=20 '%N,'L=5 '),('XT12 t9 vb vss vss %s L=4 W=1 '%N,'L=2 W=2.5 ')):
        assert body.count(a)==1,a; body=body.replace(a,re.sub(r'L=\d+ (W=1 )?$',b,a))
    # clr (amplifier in reset, at power-up or after an electrode jump) returns the held peak to its floor, so the first real beat is not hidden by the jolt
    body=body.replace('* ---- 5.','XSc ph clr ef vss %s L=0.5 W=0.42 nf=1\n* ---- 5.'%N,1); assert 'XSc' in body
    assert W('XM5a')==W('XM5b')==W('XM6a')==W('XM6b') and 1.5<W('XM7a')/(2*W('XM6a'))<1.7,'threshold floor ratio broken'
    out=head+EXTRA+AREA+'\n.subckt rpeak_detector_v9 ecg fire refr win vref vg vb vdd vss h p n e e0 ph vth s gate sp arm w ew q rw cz d az clr\n'+body+SLOPE+logic+TIM+AMP+'.ends\n'
    for k,v in s.items(): out=out.replace('@%s@'%k,str(v))
    assert '@' not in out.replace('@LO','').replace('@HI',''),re.findall(r'@\w+@',out); return out
SAVE='fire refr win vref vg h e e0 ph vth s gate sp arm w ew q rw cz d az vb ecg'.split()
def bench9(name,t,vmv,cosim=True,corner='tt',temp=37,vdd=.9,step='0.5m',tmo=900,tol=None,iref=IU,net=None,front=None,top='',extra='',**ov):
    os.makedirs(RUN,exist_ok=True); tol=tol or ('reltol=0.01 abstol=1e-13 vntol=1e-4 trtol=20' if cosim else 'reltol=1e-3 abstol=1e-14 vntol=1e-5 trtol=1')
    pts=np.c_[t,vmv*1e-3+(.45 if front is None else 0)]; pw='\n'.join('+ '+' '.join('%.7g %.6g'%tuple(z) for z in pts[i:i+8]) for i in range(0,len(pts),8)); f=os.path.join(RUN,name)
    nt=(net or netlist9(cosim,**ov)).replace('out_high=0.9','out_high=%g'%vdd).replace('in_low=@LO in_high=@HI','in_low=%g in_high=%g'%(vdd/2-5e-5,vdd/2+5e-5))
    ic=dict(h=.42,w=.42,p=.42,n=.42,s=.42,d=.42,cz=.42,ph=.29,vth=.28,refr=0,win=0,vref=.42,vg=.66,vb=.31,q=.25,**({} if cosim else dict(arm=0,fire=0)))
    open(f+'.spice','w').write(f"""* {name}
.lib {LIB} {corner}
.option scale=1.0u method=gear {tol} gmin=1e-15 itl4=100 cshunt=1e-15 temp={temp}
Vdd vdd 0 {vdd}
{top or f'Iref vdd vb {iref}'+chr(10)+f'XMb vb vb 0 0 {N} L=20 W=0.42 nf=1'}
Vecg {'ecg' if front is None else 'src'} 0 pwl(
{pw} )
{front or ''}
{nt}
Xbias vb vref vg vdd 0 bias9
Xdet ecg fire refr win vref vg vb vdd 0 h p n e e0 ph vth s gate sp arm w ew q rw cz d az {'rs' if front else '0'} rpeak_detector_v9
.ic {' '.join('v(%s)=%s'%z for z in ic.items())}
{extra}
.tran {step} {t[-1]:.6g} 0 {step} uic
.control
set num_threads=1
set wr_singlescale
set wr_vecnames
run
wrdata {name}.txt {' '.join('v(%s)'%k for k in SAVE)} i(Vdd)
quit
.endc
.end
""")
    if os.path.exists(f+'.txt'): os.remove(f+'.txt')
    import time; t0=time.time()
    try: r=subprocess.run([NG,'-b',name+'.spice'],capture_output=True,text=True,cwd=RUN,timeout=tmo); log=r.stdout+r.stderr
    except subprocess.TimeoutExpired: raise RuntimeError('TIMEOUT '+name)
    if not os.path.exists(f+'.txt'): raise RuntimeError(log[-1200:])
    a=np.loadtxt(f+'.txt',skiprows=1)
    if a[-1,0]<t[-1]-.01: raise RuntimeError('STOPPED EARLY at %.3f s: '%a[-1,0]+log[-300:])   # a solver abort still writes a partial file
    o={'t':a[:,0]}; o.update({k:a[:,i+1] for i,k in enumerate(SAVE+['idd'])}); o['wall']=time.time()-t0
    x=o['fire']/vdd; i=np.where((x[:-1]<.5)&(x[1:]>=.5))[0]; o['fires']=o['t'][i+1]; x=o['refr']/vdd; i=np.where((x[:-1]<.5)&(x[1:]>=.5))[0]; o['first']=o['t'][i+1]
    q=o['t']>.6; o['pW']=-np.trapezoid(o['idd'][q],o['t'][q])/(o['t'][-1]-.6)*vdd*1e12; return o
def ecgseg(rec,t0,T,up=4):
    d=load(rec,up); t,v=seg(d,t0,T,P8['G'],up); r=domref(d,up)-t0; return t,v,r[(r>0)&(r<T-.08)]
def final_err(o,ref,tmin=1.):
    """last FIRE within 150 ms of each dominant peak: error [ms]"""
    f=o['fires']; L=[]
    for x in ref[ref>tmin]:
        c=f[abs(f-x)<.15]; L.append(1e3*(c[-1]-x) if len(c) else np.nan)
    return np.array(L)
if __name__=='__main__': open(os.path.join(HERE9,'spice','rpeak_detector_v9.spice'),'w').write(netlist9(False)); print('written')
