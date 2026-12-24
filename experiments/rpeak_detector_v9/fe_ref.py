"""Reference + amplifier only (24 pF load in place of the detector): start-up and quiet behaviour with the real bias. Fast compared with the full chip."""
from top9 import *
CELLS=(lambda t:t[:t.index('.subckt rpeak_detector_v9')])(netlist9(False))   # logic gates
NODES='ecg xfe.out xfe.lp rs vb xfe.vr xfe.ip xfe.im xfe.hi xfe.lo por xfe.tl'.split()
def fe(a):
    n,r,T,kw=a; kw=dict(kw); vdd=kw.get('vdd',.9); c=kw.get('corner','tt'); own=kw.get('own',True); f=os.path.join(RUN,'f_'+n)
    t,v,ref=ecgseg(r,300.,T); jump=kw.get('jump',0); mv=v/P8['G']*kw.get('amp',1)+jump/(1+np.exp(-(t-1.6)/.002)); pts=np.c_[t,mv*1e-3]; pw='\n'.join('+ '+' '.join('%.7g %.6g'%tuple(z) for z in pts[i:i+8]) for i in range(0,len(pts),8))
    vr={'ss':.416,'ff':.366}.get(c,.391); err=''
    for st in ('0.5m','0.37m','0.23m'):
        open(f+'.spice','w').write(f"""* {n}
.lib {LIB} {c}
.option scale=1.0u method=gear {TOL} gmin=1e-15 itl4=100 cshunt=1e-15 temp={kw.get('temp',37)}
Vdd vdd 0 {vdd}
{top() if own else f'Iref vdd vb {IU}'+chr(10)+f'XMb vb vb 0 0 {N} L=20 W=0.42 nf=1'}
XCb vb 0 {C} W=100 L=100
Vecg src 0 pwl(
{pw} )
{front(own,force=kw.get('force',True),vr=vr)}
CL ecg 0 24p
{CELLS}
.ic v(vb)=.31 v(ecg)=.256
.tran {st} {T-.001} 0 {st} uic
.control
set num_threads=1
set wr_singlescale
set wr_vecnames
run
wrdata f_{n}.txt {' '.join('v(%s)'%k for k in NODES)} i(Vdd)
quit
.endc
.end
""")
        if os.path.exists(f+'.txt'): os.remove(f+'.txt')
        try: q=subprocess.run([NG,'-b','f_'+n+'.spice'],capture_output=True,text=True,cwd=RUN,timeout=700); err=(q.stdout+q.stderr)[-300:]
        except subprocess.TimeoutExpired: err='timeout'; continue
        if os.path.exists(f+'.txt'):
            z=np.loadtxt(f+'.txt',skiprows=1)
            if z[-1,0]>T-.02: return n,z,ref
            err='stopped at %.2f '%z[-1,0]+err
    return n,None,err
def show(n,z,ref):
    if z is None: print(n,'FAILED',ref); return
    t=z[:,0]; R=z[:,4]>.4; k=np.where(R[1:]&~R[:-1])[0]; j=np.where(~R[1:]&R[:-1])[0]
    print(n,'| resets on',t[k+1].round(3).tolist(),'off',t[j+1].round(3).tolist(),'|',{c:[round(float(np.interp(x,t,z[:,i+1])),3) for x in (.5,1,1.4,2,3,4) if x<t[-1]] for i,c in enumerate(NODES) if c not in('rs',)},flush=True)
CASES={'vlo':(106,4.2,dict(vdd=.81)),'ff':(106,4.2,dict(corner='ff')),'ss':(106,4.2,dict(corner='ss')),'tt111':(111,4.2,{}),'jp100':(100,5.,dict(own=False,jump=10.)),'jn203':(203,5.,dict(own=False,jump=-10.))}
if __name__=='__main__':
    import matplotlib; matplotlib.use('Agg')
    k=sys.argv[1:] or list(CASES)
    with ThreadPoolExecutor(6) as ex:
        for n,z,ref in ex.map(fe,[(c,)+CASES[c] for c in k]): show(n,z,ref); z is not None and np.save(os.path.join(RUN,'f_%s.npy'%n),z)
