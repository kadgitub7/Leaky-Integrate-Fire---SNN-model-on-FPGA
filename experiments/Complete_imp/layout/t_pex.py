"""blocks with their extracted wiring against the schematic. usage: t_pex.py fe|dly [versions]   versions: sch (schematic), v1 (first drawing), v2 (shielded), pex (final: shielded and compensated)"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','feature_extractor'))
from fx import *; from concurrent.futures import ThreadPoolExecutor; import pex,fxckt
HERE_=os.path.dirname(os.path.abspath(__file__)); TMP=os.path.join(os.environ['TEMP'],'clf2')
SYS=open(os.path.join(HERE_,'..','feature_extractor','spice','ecg_system_v10.spice' if os.environ.get('V10') else 'ecg_system.spice')).read(); NEW='_10' if os.environ.get('V10') else ''      # V10=1: amplifiers of 29 December
CELL={1.436:'fdly_d1',4.785:'fdly_d2',6.317:'fdly_d3',2.22:'fdly_c1',.3:'fdly_u1',.15:'fdly_ds',.1:'fdly_c2'}      # the delay cells of the extractor by capacitor size
def sub(n): return re.search(r'(?ms)^\.subckt %s .*?^\.ends'%n,SYS)[0]
def ext(n,v):
    return pex.sim(n+(NEW if n in('fe9','fe2') else ''),n) if v=='pex' else pex.sim(n,d=os.path.join(TMP,'lay_'+v))
def fe(a,n='fe9'):
    v,mode=a; T=1.2; t=np.arange(0,T+.001,.001); on=np.clip((t-.1)/.05,0,1)
    dx=.5e-3*np.sin(2*np.pi*10*t)*on if mode=='dm' else 0*t; cm=10e-3*np.sin(2*np.pi*60*t)*on if mode=='cm' else 0*t
    cell=sub(n) if v=='sch' else ext(n,v); fx=lambda t:t if n=='fe9' else re.sub(r'v\(ecg0\)=\S+','',t).replace('xfe0.out','ecg0')
    d=run(f'pexfe{NEW}_{n}_{v}_{mode}',f"""* fe
{lib('tt')}
{SLOW}
.temp 37
{v9('smt','nor2','nand2','inv')}
{cell}
Vdd vdd 0 .9
I0 0 vb 95p
{DIO}
{pwl('ep','ep0',t,.3+dx/2+cm)}
{pwl('en','en0',t,.3-dx/2+cm)}
{front(0).replace(' fe9',' '+n)}
Cl ecg0 0 {12 if n=='fe9' else 6}p
.ic v(vb)=.298 v(vdd)=.9
{fx(ics(0,0.))}
{FORCE}
{fx(presets(0))}
.tran .5m {T} 0 .5m uic
.control
run
wrdata @OUT@ v(ecg0) v({'xfe0.out' if n=='fe9' else 'ecg0'}) v(xfe0.vr) i(vdd)
quit
.endc
.end
""",timeout=600); t=d[:,0]; u=np.arange(.6,1.2-1e-9,.0002); f=10 if mode=='dm' else 60; r=[]
    for k in (0,1): y=np.interp(u,t,d[:,1+2*k]); A=np.c_[np.sin(2*np.pi*f*u),np.cos(2*np.pi*f*u),np.ones(len(u)),u]; c=np.linalg.lstsq(A,y,rcond=None)[0]; r.append(np.hypot(c[0],c[1]))
    return v,mode,r,y.mean(),-np.interp(u,t,d[:,7]).mean()
def dly(a):
    v,cf=a; cell='fdly' if v!='pex' else CELL.get(cf,'fdly')
    s=[sub(k) for k in ('fi','fsmt')]; c=sub('fdly').replace('{sqrt(cf*500)}',f'{(cf*500)**.5:.4f}') if v=='sch' else pex.sim(cell); pins='st q vb pv vdd' if v=='sch' else re.search(r'\.subckt \S+ (.*)',c)[1].replace('vss','0'); T=.0065*cf+.025
    d=run(f'pexdly_{v}_{cf}',f"""* delay
{lib('tt')}
{SLOW}
.temp 37
{chr(10).join(s)}
{c}
Vdd vdd 0 .879
I0 0 vb 88.3p
{m('Mb','vb','vb','0','0',N,.42,20)}
{m('Mc','pv','vb','0','0',N,.42,20)}
{m('Md','pv','pv','vdd','vdd',P,.42,20)}
Vst st 0 pwl(0 0 .01 0 .01001 .879)
X1 {pins} {cell}
Cl q 0 5f
.ic v(vb)=.29 v(pv)=.55 v(x1.x)=0 v(q)=0 v(x1.d)=.879
.tran .1m {T} 0 .1m uic
.control
run
wrdata @OUT@ v(q) v(x1.x) v(x1.d) v(vb)
quit
.endc
.end
""",timeout=300); t=d[:,0]; q=d[:,1]; i=np.flatnonzero(q>.44); return v,cf,(np.interp(.44,q[i[0]-1:i[0]+1],t[i[0]-1:i[0]+1])-.01)*1e3 if len(i) else None,d[-1,3]
if __name__=='__main__':
    w=sys.argv[1]; V=sys.argv[2:]
    if w=='dly':
        
        R={r[:2]:r[2] for r in ThreadPoolExecutor(4).map(dly,[(v,cf) for cf in CELL for v in ('sch','pex')])}
        for cf in CELL: a,b=R['sch',cf],R['pex',cf]; print(f'delay cell cf {cf:g}: schematic {a:.3f} ms, with wiring {b:.3f} ms ({(b/a-1)*100:+.2f} %)',flush=True)
    else:
        n=w if w!='fe' else 'fe9'; R=list(ThreadPoolExecutor(4).map(lambda a:fe(a,n),[(v,m_) for v in (V or ('sch','v1','v2','pex')) for m_ in ('dm','cm')])); g={}
        for v,m_,r,dc,i in R: g[v,m_]=r; 
        for v in dict.fromkeys(a[0] for a in R): a,b=g[v,'dm'],g[v,'cm']; print(f'{n} {v}: gain at 10 Hz {a[0]/.5e-3:.1f} (amplifier {a[1]/.5e-3:.1f}), common mode 60 Hz gain {b[0]/10e-3:.3f}, rejection {20*np.log10(a[0]/.5e-3/(b[0]/10e-3)):.1f} dB',flush=True)
