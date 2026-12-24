"""Amplifier small-signal response with its real bias network: gain, group delay vs frequency, input noise. No time-stepping, so no solver stalls."""
from fe_only import *
def ac(nm,subs=(),corner='tt',vdd=.9,temp=37,cl=24.):
    fe_=FE
    for a,b in subs: assert a in fe_,a; fe_=fe_.replace(a,b)
    drop=('XP1','XP2','XP3','XCr','XPt','XCt','XIp','XH','XGa','XGb','XGc','XGd','XGt','XGk','XGi','XGj','XGn')   # core only: bias held at settled values, reset off; lp follower stays as load
    fe_='\n'.join(l for l in fe_.split('\n') if not l.startswith(drop)).replace('.ends','I0r 0 vr 30p\nVrs rs 0 0\nLdc1 im out 1e11\nLdc2 ip vr 1e11\n.ends').replace('{vr}',str({'tt':.36,'ss':.384,'ff':.337}[corner]))
    SM=netlist9(True); SM=''.join(m+'\n' for m in re.findall(r'^\.subckt (?:smt|nor2|nand2|inv) .*?^\.ends',SM,re.S|re.M)); n='fac_'+nm; f=os.path.join(RUN,n)
    # DC/AC: the power-on timer is finished, so por is held at vdd
    open(f+'.spice','w').write(f"""* ac
.lib {LIB} {corner}
.option scale=1.0u reltol=1e-4 abstol=1e-16 vntol=1e-7 gmin=1e-17 temp={temp} itl1=2000
Vdd vdd 0 {vdd}
I0 0 vb 30p
XMb vb vb 0 0 {N} L=20 W=0.42 nf=1
Vs src 0 dc 0 ac 1
Vpor por 0 {vdd}
Ep ep 0 vol='0.5*v(src)+0.3'
En en 0 vol='-0.5*v(src)+0.3'
{SM}{fe_}
Xfe ep en ecg por rs vb vdd 0 fe9
Cl ecg 0 {cl}p
.nodeset v(vb)=.298 v(ecg)=.24 v(xfe.vr)=.39 v(xfe.ip)=.36 v(xfe.im)=.36 v(xfe.out)=.355 v(xfe.x)=.26 v(xfe.tl)=.117 v(xfe.lp)=.355 
.control
set wr_singlescale
op
print v(ecg) v(xfe.ip) v(xfe.im) v(xfe.out) v(xfe.vr) v(xfe.x) v(xfe.tl) v(rs) i(vdd)
ac dec 40 0.01 2000
wrdata {n}.txt vm(ecg) vp(ecg)
noise v(ecg) Vs dec 40 0.5 150 1
setplot noise2
print inoise_total onoise_total
print all
quit
.endc
.end
""")
    if os.path.exists(f+'.txt'): os.remove(f+'.txt')
    r=subprocess.run([NG,'-b',n+'.spice'],capture_output=True,text=True,cwd=RUN,timeout=150); o=r.stdout
    if not os.path.exists(f+'.txt'): return nm+' no output '+(o+r.stderr)[-300:]
    a=np.loadtxt(f+'.txt'); F,M,P=a[:,0],a[:,1],np.unwrap(a[:,2]); gd=-np.gradient(P,2*np.pi*F)*1e3; g=lambda x:float(np.interp(x,F,gd)); m=float(np.interp(20,F,M)); hi=F[(F>10)&(M<m/2**.5)]; lo=F[(F<10)&(M<m/2**.5)]
    q={k:float(re.search(re.escape(k)+r'\s*=\s*([-+\d.e]+)',o)[1]) if re.search(re.escape(k)+r'\s*=\s*([-+\d.e]+)',o) else np.nan for k in ('v(ecg)','v(xfe.vr)','v(xfe.ip)','v(xfe.im)','v(xfe.out)','v(xfe.x)','v(xfe.tl)','v(rs)','i(vdd)','onoise_total')}
    return '%-14s gain %5.1f band %.3f-%.0f Hz | delay ms at 5/10/20/40 Hz %.2f %.2f %.2f %.2f | input noise 0.5-150 Hz %.1f uV | vr %.3f ecg %.3f ip %.3f im %.3f out %.3f x %.3f tl %.3f rs %.2f | %.0f pA'%(nm,m,lo[-1] if len(lo) else 0,hi[0] if len(hi) else 0,g(5),g(10),g(20),g(40),q['onoise_total']/m*1e6,q['v(xfe.vr)'],q['v(ecg)'],q['v(xfe.ip)'],q['v(xfe.im)'],q['v(xfe.out)'],q['v(xfe.x)'],q['v(xfe.tl)'],q['v(rs)'],-q['i(vdd)']*1e12)
def pair(W,L): return [('XM1 x ip tl vss %s L=4 W=100'%N,'XM1 x ip tl vss %s L=%g W=%g'%(N,L,W)),('XM2 out im tl vss %s L=4 W=100'%N,'XM2 out im tl vss %s L=%g W=%g'%(N,L,W))]
def cf(w): return [('XCf im out %s W=8 L=8'%C,'XCf im out %s W=%g L=%g'%(C,w,w)),('XCg ip vr %s W=8 L=8'%C,'XCg ip vr %s W=%g L=%g'%(C,w,w))]
if __name__=='__main__':
    V=[(c,dict(corner=c)) for c in ('tt','ss','ff')]+[('vlo',dict(vdd=.81)),('ss_vlo',dict(corner='ss',vdd=.81)),('t25',dict(temp=25))]
    def s(a):
        try: return ac(a[0].replace(' ','_').replace('=','').replace('/','_').replace('+','_'),**a[1])
        except Exception as e: return a[0]+' FAILED '+repr(e)[:200]
    for x in ThreadPoolExecutor(3).map(s,V): print(x,flush=True)
