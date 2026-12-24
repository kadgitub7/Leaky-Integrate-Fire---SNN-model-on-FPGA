"""Front end alone with its real bias network: DC levels, gain on a QRS-like pulse, supply current."""
from top9 import *
def fe(nm,sub=FE,vdd=.9,corner='tt',amp=2.,T=.6,neg=False,force=True,t0=.35,st='0.5m'):
    vr={'ss':.416,'ff':.366}.get(corner,.391)
    SM=netlist9(True); SM=''.join(m+'\n' for m in re.findall(r'^\.subckt (?:smt|nor2|nand2|inv) .*?^\.ends',SM,re.S|re.M)); assert SM.count('.ends')==4
    n='feo_'+nm; t=np.arange(0,T,1e-3); v=amp*np.exp(-.5*((t-t0)/.01)**2)*(-1 if neg else 1); pts=np.c_[t,v*1e-3]; pw='\n'.join('+ '+' '.join('%.6g %.7g'%tuple(z) for z in pts[i:i+8]) for i in range(0,len(pts),8)); K=['ecg','xfe.vr','xfe.ip','xfe.im','xfe.out','xfe.tl','xfe.x']
    open(os.path.join(RUN,n+'.spice'),'w').write(f"""* fe
.lib {LIB} {corner}
.option scale=1.0u method=gear reltol=3e-3 abstol=1e-13 vntol=5e-6 trtol=10 gmin=1e-15 cshunt=1e-15 temp=37
Vdd vdd 0 {vdd}
I0 0 vb 30p
XMb vb vb 0 0 {N} L=20 W=0.42 nf=1
Vs src 0 pwl(
{pw} )
{SM}{front(force=force,vr=vr)}Cl ecg 0 24p
.ic v(vb)=.298 v(ep)=.3 v(en)=.3
.tran {st} {T} 0 {st} uic
.control
set wr_singlescale
run
wrdata {n}.txt {' '.join('v(%s)'%k for k in K)} i(vdd)
quit
.endc
.end
"""); f=os.path.join(RUN,n+'.txt')
    if os.path.exists(f): os.remove(f)
    r=subprocess.run([NG,'-b',n+'.spice'],capture_output=True,text=True,cwd=RUN,timeout=900)
    if not os.path.exists(f): return r.stderr[-400:]
    a=np.loadtxt(f); T_=a[:,0]; q=(T_>t0-.15)&(T_<t0-.06); b=dict(zip(K+['i'],a[q,1:].mean(0))); w=(T_>t0-.05)&(T_<t0+.05); k=np.argmax(abs(a[w,1]-b['ecg'])); return '%s | quiet %s | supply %.0f pA | pulse gain %.0f, delay %.2f ms'%(nm,{x:round(float(b[x]),3) for x in K},-b['i']*1e12,(a[w,1][k]-b['ecg'])/(amp*1e-3)*(-1 if neg else 1),(T_[w][k]-t0)*1e3)
def safe(a):
    try: return fe(*a[0],**a[1])
    except Exception as e: return a[0][0]+' FAILED '+type(e).__name__
if __name__=='__main__':
    J=[(('tt',),{}),(('vlo',),dict(vdd=.81,st='0.23m')),(('vlo_b',),dict(vdd=.81,st='0.37m')),(('vhi',),dict(vdd=.99)),(('ss',),dict(corner='ss')),(('ff',),dict(corner='ff')),(('neg',),dict(neg=True)),(('cold_start',),dict(force=False,T=3.,t0=2.7))]
    if len(sys.argv)>1: J=[j for j in J if j[0][0] in sys.argv[1:]]
    for s in ThreadPoolExecutor(3).map(safe,J): print(s,flush=True)
