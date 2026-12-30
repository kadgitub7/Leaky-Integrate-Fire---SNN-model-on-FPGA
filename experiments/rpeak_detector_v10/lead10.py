"""amplifier + detector alone on real ECG, transistor level, in a corner: v9 against v10. Start values: settled levels of this corner (v10: from its own operating point), then several beats to settle.
usage: lead10.py v9|v10 corner supply record t0 T   -> results/lead_<ver>_<corner>_<supply>_<rec>_<t0>.npz, one line per beat"""
import sys,os; A=sys.argv[1:]; sys.argv=['x','none']; ver,co,VS,k,t0,T=A[0],A[1],float(A[2]),A[3],float(A[4]),float(A[5])
for a,b in (('MAXSTEP','.03'),('TR','5'),('CT','1e-15'),('AT','1e-13'),('RT','1e-4'),('TRIG','first')): os.environ.setdefault(a,b)
import build10 as B; os.chdir(B.FXD)
import corner,e2e,re,numpy as np,time
QS=co if co in ('tt','ss','ff') else 'tt'; I0=dict(sf=88.3,fs=88.3)      # sf, fs: no quiet run of the whole front end: typical one + own operating point
corner.C0[co]=(VS,)+tuple(corner.C0[QS][1:]); corner.CZ[co]=corner.CZ[QS]
if QS!=co: corner.F=(lambda f:lambda c:f('tt') if c==co else f(c))(corner.F)
W='trig ecg0 d_e d_vth d_ph d_arm d_win d_refr d_cz d_vref d_sp d_h d_e0 rs0 xfe0.out'.split(); keep={}; TAG=os.environ.get('TAG','')
class Stop(Exception): pass
def runt(name,n,T,**kw):
    n=re.sub(r'(?m)^(Xf |Xfe1 |Bh1\d ).*\n(\+.*\n)*','',n); q=' '.join(f'v({x})' for x in W)+' i(vdd) i(vdt)'; n=re.sub(r'(?m)^\.save .*$','.save '+q,n); n=re.sub(r'(?m)^(wrdata \S+) .*$',lambda m:m[1]+' '+q,n)
    n='\n'.join(l if not l.startswith('.ic') else re.sub(r' v\((xf|xfe1)\.[^)]*\)=\S+','',l) for l in n.split('\n'))
    import t_op; t_op.I0[co]=float(np.load(corner.F(co))['I']); d=t_op.go((ver,(co,VS,37)))[4]; Q=dict(zip(*[np.load(corner.F(co))[z].tolist() for z in ('n','v')])); F={}      # own operating point of this version; what the last beats left is kept as a difference
    if ver=='v10' or QS!=co:
        n=B.patch(n) if ver=='v10' else n
        for a in ('h','p','n','e','e0','ph','vth','s','d','w','ew'): F['d_'+a]=(d['d_'+a],Q['d_'+a])
        F['d_vref']=(d['d_vref'],Q['d_vref']); F['xdet.ef']=(d['xdet.ef'],Q['xdet.ef']); F['xdet.wn']=(d['xdet.wn'],Q['xdet.wn'])
        for i in (1,2,3,5,6,7,9,10,11,13,14,15): F[f'xdet.xo{i}.x']=(d[f'x_{i}'],None)
        F['xdet.xo4.x'],F['xdet.xo8.x'],F['xdet.xo16.x']=F['xdet.xo3.x'],F['xdet.xo7.x'],F['xdet.xo15.x']; F['d_cz']=(d['d_cz'],None); F['d_ph']=(d['xdet.ef'],Q['xdet.ef'])
        def sub(m):
            a,b=m[1],float(m[2]); return m[0] if a not in F else f'v({a})={F[a][0]+(b-F[a][1] if F[a][1] is not None else 0):.6g}'
        n='\n'.join(re.sub(r'v\(([^)]+)\)=(\S+)',sub,l) if l.startswith('.ic') else l for l in n.split('\n')); dv=d['d_e0']-Q['d_e0']; n=re.sub(r"(Bd[34] d_(?:ph|vth) 0 I='.*?-)([\d.]+)\)",lambda m:f'{m[1]}{float(m[2])+dv:.5f})',n)
    if ver=='v10': n='\n'.join(re.sub(r'v\(xfe0\.(x|la|ha|ga)\)=\S+','',l) if l.startswith('.ic') else l for l in n.split('\n'))
    e2e.record.__dict__.clear(); import gc,ctypes; gc.collect(); ctypes.windll.kernel32.SetProcessWorkingSetSize(ctypes.c_void_p(-1),ctypes.c_size_t(-1),ctypes.c_size_t(-1))      # this process only waits while ngspice runs: give the memory back
    keep['d']=orig(f'lead{TAG}_{ver}_{co}{VS:g}_{k}_{t0:.0f}',n,T,**kw); raise Stop
import det
while not .26<det.state(k,(round(t0*e2e.FU)+1e-4)/e2e.FU)['since']<.5: t0+=.02      # quiet stretch between two beats
orig=corner.runt; corner.runt=runt; w0=time.time()
try: corner.go(co,k,t0,T)
except Stop: pass
d=keep['d']; t=d[:,0]; C={x:d[:,i+1] for i,x in enumerate(W)}; up=lambda x:t[1:][(x[1:]>VS/2)&(x[:-1]<=VS/2)&(t[1:]>.05)]; f=up(C['trig']); rf=up(C['d_refr']); R=np.array(e2e.record(k)[1],float); t0_=(round(t0*e2e.FU)+1e-4)/e2e.FU; R=(R/e2e.FU if R.max()>2000 else R)-t0_; R=R[(R>.05)&(R<T-.03)]
g=np.arange(0,T,1e-3); np.savez_compressed(os.path.join(B.HERE10,'results',f'lead{TAG}_{ver}_{co}_{VS:g}_{k}_{t0:.0f}.npz'),fires=f,first=rf,R=R,t=g,**{x:np.interp(g,t,C[x]).astype('f4') for x in W}); i=t>.1; pw=-np.trapezoid(d[i,len(W)+1]+d[i,len(W)+2],t[i])/(T-.1)*VS*1e9
o=[]
for r in R: q=f[(f>r-.1)&(f<r+.12)]; o.append('miss' if not len(q) else '/'.join(f'{(x-r)*1e3:.1f}' for x in q))
fp=[x for x in f if not ((x>R-.1)&(x<R+.12)).any()]; j=t>.6; e=C['d_e'][j]; print(f'{ver} {co} {VS:g} V {k}@{t0:.0f}: FIRE after R, ms: {" ".join(o)} | false {np.round(fp,3).tolist()} | gain check ecg {np.ptp(C["ecg0"][j])*1e3:.0f} mV, e {(e.max()-np.median(np.interp(g[600:],t,C["d_e"])))*1e3:.1f}, vth-e {np.median(np.interp(g[600:],t,C["d_vth"]-C["d_e"]))*1e3:.1f} mV | {pw:.2f} nW | {time.time()-w0:.0f} s',flush=True)
