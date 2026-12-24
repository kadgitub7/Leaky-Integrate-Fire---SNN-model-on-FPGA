"""Chip level: electrodes (mV) -> front-end amplifier -> detector, biased from the on-chip reference. All SKY130."""
import pickle; from build9 import *; import ref9
FE=f'''* ---- front end: AC-coupled OTA amplifier (gain ~ 80) + follower; an on-chip timer resets the bias nodes at power-up
* rs high = amplifier in reset (power-up or electrode jump): beats seen then are not valid
.subckt fe9 inp inn ecg por rs vb vdd vss
XP1 pb vb vss vss {N} L=20 W=0.42 nf=1
XP2 pb pb vdd vdd {PF} L=20 W=0.42 nf=1
XP3 vr pb vdd vdd {PF} L=20 W=0.42 nf=1
* stacked diode sets vr ~0.39 V: room for ~2 mV of downward baseline wander at the output
XVr vr vr vm vss {N} L=99 W=0.42 nf=1
XVs vm vr vss vss {N} L=99 W=0.42 nf=1
XCr vr vss {C} W=50 L=50
* capacitors: c0 (top plate) on the high-impedance node, c1 (bottom plate, substrate parasitic) on the driven one. The PDK model has ~0.1 mohm in
* series with c1; on a Tohm node its round-off acts like a 0.4 pA current and ramps the node 12 mV/s
XCp ip inp {C} W=120 L=120
XCn im inn {C} W=120 L=120
XCf im out {C} W=8 L=8
XCg ip vr {C} W=8 L=8
XRpa mp mp ip ip {PF} L=10 W=0.42 nf=1
XRpb mp mp vr vr {PF} L=10 W=0.42 nf=1
XRna mn mn im im {PF} L=10 W=0.42 nf=1
XRnb mn mn out out {PF} L=10 W=0.42 nf=1
* power-on timer: ~10 pA into 20 pF holds the bias nodes in reset for ~0.9 s, then draws nothing
XPt por pb vdd vdd {PF} L=60 W=0.42 nf=1
XCt por vss {C} W=100 L=100
XIp por rp vdd vss smt
* saturation recovery: lp follows the output with a slew limit of ~0.4 V/s, so beats barely move it but a stuck output does;
* two comparators with 16:1 input pairs trip at +-n.Vt.ln(16) ~ 108 mV around vr and close the reset switches until lp is back
XLa la out lt vss {N} L=6 W=8 nf=1
XLb lp lp lt vss {N} L=6 W=8 nf=1
XLc la la vdd vdd {PF} L=6 W=12 nf=1
XLd lp la vdd vdd {PF} L=6 W=12 nf=1
XLt lt vb lt2 vss {N} L=20 W=0.42 nf=1
XLu lt2 vb vss vss {N} L=20 W=0.42 nf=1
XCl lp vss {C} W=140 L=140
XHa ha vr ht vss {N} L=4 W=16 nf=1
XHb hi lp ht vss {N} L=4 W=1 nf=1
XHc ha ha vdd vdd {PF} L=6 W=12 nf=1
XHd hi ha vdd vdd {PF} L=6 W=12 nf=1
XHt ht vb vss vss {N} L=20 W=0.42 nf=1
XHk hi vss {C} W=22 L=22
XGa ga vr gt vss {N} L=4 W=1 nf=1
XGb lo lp gt vss {N} L=4 W=16 nf=1
XGc ga ga vdd vdd {PF} L=6 W=12 nf=1
XGd lo ga vdd vdd {PF} L=6 W=12 nf=1
XGt gt vb vss vss {N} L=20 W=0.42 nf=1
XGk lo vss {C} W=22 L=22
* hi is high (normal) until lp exceeds vr by the margin; lo is low (normal) until lp falls below vr by the margin
XHi hi bh vdd vss smt
XGi lo gl vdd vss smt
XGj rp bh rn vdd vss nor2
XGn rn gl rs vdd vss nand2
* reset switches touching ip/im sit in an isolated p-well (deep n-well) at vr: in the substrate their ~10 fA junction leakage would drag the
* high-impedance inputs down ~180 mV within minutes and starve the amplifier. The im switch is a T: its middle node is parked at vr.
XSp ip rs vr vr {N} L=0.5 W=0.42 nf=1
XSn im rs mt vr {N} L=0.5 W=0.42 nf=1
XSo mt rs out vss {N} L=0.5 W=1 nf=1
XSk mt rsb vr vss {N} L=0.5 W=1 nf=1
XGo rs rsb vdd vss inv
XM1 x ip tl vss {N} L=10 W=60 nf=1
XM2 out im tl vss {N} L=10 W=60 nf=1
XM3a x x vdd vdd {PF} L=3 W=75 nf=1
XM3b x x vdd vdd {PF} L=3 W=75 nf=1
XM4a out x vdd vdd {PF} L=3 W=75 nf=1
XM4b out x vdd vdd {PF} L=3 W=75 nf=1
XMt tl vb vss vss {N} L=4 W=22.4 nf=1
XMF vdd out ecg ecg {N} L=0.5 W=100 nf=1
XMG vdd out ecg ecg {N} L=0.5 W=100 nf=1
* buffer current is set by the detector's 24 pF input: at 164 pA the ECG was cut at 30 Hz and delay varied 2.4-6 ms with beat width
XMFt ecg vb vss vss {N} L=4 W=6.72 nf=1
.ends
'''
FORCE="""* simulation only: jump over the ~1 s power-on phase by presetting the slow nodes for 20 ms
.model swf sw vt=.5 vh=.1 ron=1e4 roff=1e17
Vf1 f1 0 pulse(1 0 20m .1m .1m 100 200)
Vf2 f2 0 {vr}
S1 xfe.vr f2 f1 0 swf
S2 xfe.ip f2 f1 0 swf
S3 xfe.im f2 f1 0 swf
S4 xfe.out f2 f1 0 swf
S5 xfe.por vdd f3 0 swf
S6 xfe.lp f2 f1 0 swf
Vf3 f3 0 pulse(0 1 25m .1m .1m 100 200)
"""
def front(own=False,force=True,vr=.391): return FE+f"""Ep ep 0 vol='0.5*v(src)+0.3'
En en 0 vol='-0.5*v(src)+0.3'
Xfe ep en ecg por rs vb vdd 0 fe9
"""+(FORCE.replace('xfe.por','por').format(vr=vr) if force else '')
def top(code=8): 
    return ref9.ref9()+'\n'.join(f'Rb{i} b{i} '+('0' if code>>i&1 else 'vdd')+' 1' for i in range(4))+f'\nXref vb su b0 b1 b2 b3 vdd 0 iref9\n* 95 pA reference into three unit mirror diodes (wide devices do not scale from W=0.42) = 30 pA per unit tail\nXMba vb vb 0 0 {N} L=20 W=0.42 nf=1\nXMbb vb vb 0 0 {N} L=20 W=0.42 nf=1\nXMbc vb vb 0 0 {N} L=20 W=0.42 nf=1\n'
TOL='reltol=3e-3 abstol=1e-13 vntol=5e-6 trtol=10'   # 0.1 mV solver error would be 8 mV after the amplifier
def go(a):
    r,own,noise,tag,kw=a; kw=dict(kw); jump=kw.pop('jump',0); T=kw.pop('T',3.2); t,v,ref=ecgseg(r,300.,T); mv=v/P8['G']+jump/(1+np.exp(-(t-1.6)/.002))
    if noise: w=resample_poly(np.random.default_rng(r).normal(0,1,2400),4,1)[:len(mv)]; mv=mv+w/w.std()*noise*1e-3
    # ECG is held at its first value for 60 ms so the power-up reset is not hit by a beat
    o=None; vr={'ss':.416,'ff':.366}.get(kw.get('corner'),.391); t0=1.2 if own else .5   # the on-chip reference needs its own start-up time before scoring
    for st in ('0.5m','0.37m'):   # the solver occasionally stalls; another step size gets past it
        try: o=bench9('%s_%d'%(tag,r),t,mv,front=front(own,vr=vr),top=top() if own else '',tmo=2200 if T<4 else 3400,tol=TOL,extra='.ic v(ecg)=.256',step=st,**kw); break
        except Exception as e: err=str(e)[-200:]
    if o is None: return r,None,'FAILED '+err
    pickle.dump(o,open(os.path.join(RUN,'%s_%d.pkl'%(tag,r)),'wb')); return r,final_err(o,ref,t0),'fires %d P %.1f nW vb %.3f vref %.3f wall %.0f'%(len(o['fires']),o['pW']/1e3,np.median(o['vb']),np.median(o['vref']),o['wall'])
def batch(J,wk=7):
    E={}
    with ThreadPoolExecutor(wk) as ex:
        for a,(r,e,s) in zip(J,ex.map(go,J)): print(a[3],r,'' if e is None else e.round(2).tolist(),s,flush=True); E.setdefault(a[3],[]).append(e if e is not None else np.zeros(0))
    for k,L in E.items():
        e=np.concatenate(L); m=np.nanmedian(e) if len(e) else np.nan; print('==',k,'beats %d missed %d lag %.2f within 1 ms %.0f%%'%(len(e),np.isnan(e).sum(),m,(abs(e-m)<=1).mean()*100))
if __name__=='__main__':
    R=(100,106,109,111,118,203,208)
    J=[(100,False,0,'t_ib',{}),(106,False,0,'t_ib',{})]+[(r,True,0,'t_ref',dict(T=4.2)) for r in (100,111)]   # quick look at the bias line first
    J+=[(106,True,0,'t_'+n,dict(T=4.2,**k)) for n,k in (('vlo',dict(vdd=.81)),('ss',dict(corner='ss')),('ff',dict(corner='ff')))]
    J+=[(r,False,0,'t_ib',{}) for r in R if r not in(100,106)]+[(r,False,0,'t_jump',dict(jump=j,T=5.)) for r,j in ((100,10.),(203,-10.))]+[(r,False,11,'t_n11',{}) for r in R]
    assert 'XC3 vb vss' in netlist9() and FE.count('.ends')==1
    batch(J,wk=6)
