"""SPICE side: converts the frontend team's cells (rpeak_chip_v9.spice, read only) to the runner used for the classifier, and holds the simulation set-up"""
from ftwin import *
from sp import *; from cells import m,c,N,P
from t_ref import lib2,NV
V9=os.path.join(os.path.dirname(os.path.abspath(__file__)),'spice','rpeak_chip_v9_snapshot_2026-12-24.spice'); FT=r'(sky130_fd_pr__[np]fet_01v8) L=([\d.]+) W=([\d.]+) nf=1'   # frozen copy: the detector team is still changing the original
def conv(t):   # given sizes -> w=..u l=..u; wide devices as parallel fingers of at most 7 um (largest bin of the PDK model)
    def f(k): w,l=float(k[3]),float(k[2]); n=int(np.ceil(w/7)); return f'{k[1]} w={w/n:.6g}u l={l:g}u'+(f' mult={n}' if n>1 else '')
    return re.sub(r'cap_mim_m3_1 W=(\S+) L=(\S+)',r'cap_mim_m3_1 w=\1 l=\2',re.sub(FT,f,'\n'.join(x for x in t.split('\n') if x[:1]!='*')))
def v9(*names): t=open(V9).read(); return '\n'.join(conv(re.search(r'(?ms)^\.subckt %s .*?^\.ends'%n,t)[0]) for n in names)
CAP="""* same capacitance as the PDK model (area + edge), without its milliohm series resistors: their rounding error (~1e-13 A) moves femtoampere nodes by tens of mV
.subckt cap_mim c0 c1 w=1 l=1
c1 c0 c1 'camimc*(w+m3_dw*1e6+tol_m3*1e6)*(l+m3_dw*1e6+tol_m3*1e6)+cpmimc*2*(w+l+2*m3_dw*1e6+2*tol_m3*1e6)'
.ends"""
_run=run
def run(name,net,**k): return _run(name,re.sub(r'(?m)^(X\S* \S+ \S+) sky130_fd_pr__cap_mim_m3_1',r'\1 cap_mim',net).replace('\n',"\n"+CAP+"\n",1),**k)
def runt(name,net,T,**k):   # transient that must reach T: the solver sometimes gives up at an edge; another step size or charge tolerance gets past it
    for st,ct in (('1m',None),('.7m',None),('.9m','1e-16'),('.4m','5e-17'),('1.3m','1e-16')):
        n=re.sub(r'(?m)^\.tran 1m (\S+) 0 1m',f'.tran {st} \\1 0 {st}',net); n=re.sub(r'chgtol=\S+',f'chgtol={ct}',n) if ct else n
        try: d=run(name,n,**k)
        except RuntimeError as e: print(name,st,'failed',str(e)[-150:]); continue
        if d[-1,0]>T*.995: return d
        print(name,'stopped at',d[-1,0],'with step',st,flush=True)
    raise RuntimeError(name+' never finished')
SLOW='.option gmin=1e-16 reltol='+os.environ.get('RT','1e-4')+' abstol=1e-14 vntol='+os.environ.get('VT','1e-6')+' chgtol='+os.environ.get('CT','2e-17')+' trtol='+os.environ.get('TR','20')+' itl1=1000 itl4=200 method=gear klu cshunt=1e-15'
def pwl(name,node,t,v): return f'V{name} {node} 0 pwl('+'\n+ '.join(' '.join(f'{a:.6g} {b:.7g}' for a,b in zip(t[i:i+8],v[i:i+8])) for i in range(0,len(t),8))+')'
def ecg(k,t0,T,lead,cm=.3):   # electrode pair, differential, mV -> V, starting at t0
    s,_,_=record(k); n=np.arange(int(t0*FU),int((t0+T)*FU)); x=s[n,lead]*1e-3; return (n-n[0])/FU,x
DIO='\n'.join(m(f'Mb{i}','vb','vb','0','0',N,.42,20) for i in range(3))
def front(lead): return f'Xfe{lead} ep{lead} en{lead} ecg{lead} por{lead} rs{lead} vb vdd 0 fe9\n'
def presets(l,vr=.391,t0=20e-3):   # simulation only: hold the slow nodes at their settled values for 20 ms through a conductance that fades to zero (the amplifier input is tied to its output, as the chip's own reset does)
    g=f"1e-5*max(0,1-time/{t0:g})**2"; return '\n'.join(f"Bh{l}{i} {a} {b_} I='{g}*(v({a})-v({b_}))'" for i,(a,b_) in enumerate(((f'xfe{l}.vr','vrf'),(f'xfe{l}.ip','vrf'),(f'xfe{l}.im',f'xfe{l}.out'),(f'xfe{l}.lp',f'xfe{l}.out'))))
FORCE='Vrf vrf 0 .391'
def ics(l,x0,vr=.391): xp,xn=.3+x0/2,.3-x0/2; return f'.ic v(ecg{l})={vr-.135} v(xfe{l}.vr)={vr} v(xfe{l}.ip)={vr} v(xfe{l}.im)={vr} v(xfe{l}.out)={vr} v(xfe{l}.lp)={vr} v(xfe{l}.x)=.26 v(xfe{l}.tl)=.1 v(xfe{l}.pb)=.55 v(xfe{l}.vm)=.05 v(xfe{l}.mp)={vr} v(xfe{l}.mn)={vr} v(xfe{l}.la)=.5 v(xfe{l}.hi)=.85 v(xfe{l}.lo)=.05 v(por{l})='+os.environ.get('POR','.9')+f' v(rs{l})=0 v(ep{l})={xp} v(en{l})={xn} v(xfe{l}.rp)=0 v(xfe{l}.bh)=0 v(xfe{l}.rn)=.9 v(xfe{l}.gl)=.9 v(xfe{l}.rsb)=.9 v(xfe{l}.mt)={vr} v(xfe{l}.lt)=.1 v(xfe{l}.lt2)=.05'
