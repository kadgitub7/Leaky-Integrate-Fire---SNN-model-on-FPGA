"""Chip level: electrodes (mV) -> front-end amplifier -> detector, biased from the on-chip reference. All SKY130."""
import pickle; from build9 import *; import ref9
FE=f'''* ---- front end: AC-coupled OTA amplifier (gain ~ 80) + follower; rs shorts the bias nodes at power-up
.subckt fe9 inp inn ecg rs vb vdd vss
XP1 pb vb vss vss {N} L=20 W=0.42 nf=1
XP2 pb pb vdd vdd {PF} L=20 W=0.42 nf=1
XP3 vr pb vdd vdd {PF} L=20 W=0.42 nf=1
XVr vr vr vss vss {N} L=88 W=0.42 nf=1
XCr vr vss {C} W=50 L=50
XCp inp ip {C} W=120 L=120
XCn inn im {C} W=120 L=120
XCf out im {C} W=8 L=8
XCg vr ip {C} W=8 L=8
XRpa mp mp ip ip {PF} L=10 W=0.42 nf=1
XRpb mp mp vr vr {PF} L=10 W=0.42 nf=1
XRna mn mn im im {PF} L=10 W=0.42 nf=1
XRnb mn mn out out {PF} L=10 W=0.42 nf=1
XSp ip rs vr vss {N} L=0.5 W=1 nf=1
XSn im rs out vss {N} L=0.5 W=1 nf=1
XM1 x ip tl vss {N} L=4 W=100 nf=1
XM2 out im tl vss {N} L=4 W=100 nf=1
XM3a x x vdd vdd {PF} L=3 W=75 nf=1
XM3b x x vdd vdd {PF} L=3 W=75 nf=1
XM4a out x vdd vdd {PF} L=3 W=75 nf=1
XM4b out x vdd vdd {PF} L=3 W=75 nf=1
XMt tl vb vss vss {N} L=4 W=22.4 nf=1
XMF vdd out ecg ecg {N} L=0.5 W=50 nf=1
XMFt ecg vb vss vss {N} L=4 W=1.12 nf=1
.ends
'''
def front(own): return FE+f'''Ecm cm 0 0 0 0
Bp ep 0 v=0.5*v(src)+0.3
Bn en 0 v=-0.5*v(src)+0.3
Vrsi rsi 0 pulse(0.9 0 60m 1m 1m 100 200)
Xfe ep en ecg {'su' if own else 'rsi'} vb vdd 0 fe9
'''.replace('Ecm cm 0 0 0 0\n','')
def top(code=8): 
    return ref9.ref9()+'\n'.join(f'Rb{i} b{i} '+('0' if code>>i&1 else 'vdd')+' 1' for i in range(4))+f'\nXref vb su b0 b1 b2 b3 vdd 0 iref9\n* 95 pA reference into a 3.2x wider mirror diode = 30 pA per unit tail\nXMb vb vb 0 0 {N} L=20 W=1.33 nf=1\n'
def go(a):
    r,own,noise,tag,kw=a; t,v,ref=ecgseg(r,300.,3.2); mv=v/P8['G']
    if noise: w=resample_poly(np.random.default_rng(r).normal(0,1,2400),4,1)[:len(mv)]; mv=mv+w/w.std()*noise*1e-3
    # ECG is held at its first value for 60 ms so the power-up reset is not hit by a beat
    try: o=bench9('%s_%d'%(tag,r),t,mv,front=front(own),top=top() if own else '',tmo=2400 if own else 1100,extra='.ic v(ep)=%.6f v(en)=%.6f v(ecg)=.25'%(.3+.5e-3*mv[0],.3-.5e-3*mv[0]),**kw)
    except Exception as e: return r,None,str(e)[-300:]
    pickle.dump(o,open(os.path.join(RUN,'%s_%d.pkl'%(tag,r)),'wb')); return r,final_err(o,ref,.5),'fires %d P %.1f nW vb %.3f vref %.3f wall %.0f'%(len(o['fires']),o['pW']/1e3,np.median(o['vb']),np.median(o['vref']),o['wall'])
def batch(J,wk=7):
    E={}
    with ThreadPoolExecutor(wk) as ex:
        for a,(r,e,s) in zip(J,ex.map(go,J)): print(a[3],r,'' if e is None else e.round(2).tolist(),s,flush=True); E.setdefault(a[3],[]).append(e if e is not None else np.zeros(0))
    for k,L in E.items():
        e=np.concatenate(L); m=np.nanmedian(e) if len(e) else np.nan; print('==',k,'beats %d missed %d lag %.2f within 1 ms %.0f%%'%(len(e),np.isnan(e).sum(),m,(abs(e-m)<=1).mean()*100))
if __name__=='__main__': batch([(r,False,0,'t_ib',{}) for r in (100,106,109,111,118,203,208)])
