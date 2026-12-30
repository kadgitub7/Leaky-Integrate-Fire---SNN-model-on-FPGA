"""rise time of go with its real driver (last two inverters of the extractor), the wiring of the drawn core (pF given) and the gates of the classifier (sequencer and dummy inverter), and whether the classifier starts. FIX=1: sequencer with two more inverters at its input. usage: t_goload.py wire_pF [...]"""
import sys,re; W=[float(x) for x in sys.argv[1:]]; sys.argv=['x']; from t_seqedge import *
FIX=os.environ.get('FIX')=='1'
if FIX and 'XQ0a' not in SEQ:
    SEQ=SEQ.replace('XQ1 gb go vdd09','XQ0a ga go vdd09 vdd09 sky130_fd_pr__pfet_01v8_hvt w=1u l=0.15u\nXQ0b ga go 0 0 sky130_fd_pr__nfet_01v8 w=0.5u l=0.5u\nXQ0c gc ga vdd09 vdd09 sky130_fd_pr__pfet_01v8_hvt w=1u l=0.15u\nXQ0d gc ga 0 0 sky130_fd_pr__nfet_01v8 w=0.5u l=0.5u\nXQ1 gb gc vdd09').replace('XQ2 gb go 0','XQ2 gb gc 0').replace('XQ3 g1 go 0','XQ3 g1 gc 0'); assert SEQ.count(' gc ')==5,SEQ.count(' gc ')
FI=re.search(r'(?ms)^\.subckt fi .*?^\.ends',n)[0]
def one(a):
    import subprocess
    co,w,sl=a; c,v,vdd,T=CORN[co]; g=2e-6; tag=f'goload{int(FIX)}_{co}_{w}_{sl*1e9:.0f}'; end=g+sl+10e-6+w*50e-6; f=TMP+tag
    t=f"* {tag}\n{lib2(c)}\n.option gmin=1e-15 reltol=1e-4 trtol=5 chgtol=1e-16 abstol=1e-13 method=gear klu cshunt=1e-15\n.temp {T}\n{SEQ}\n{FI}\nXa in gob v09 fi\nXb gob go v09 fi\nXs go en stb v09 vdda seq\nXp gox go v09 v09 sky130_fd_pr__pfet_01v8 w=1u l=0.5u\nXn gox go 0 0 sky130_fd_pr__nfet_01v8 w=0.42u l=0.5u\nCw go 0 {w}p\nV9 v09 0 {v}\nVd vdda 0 {vdd}\nVi in 0 pwl(0 0 {g} 0 {g+sl} {v})\nC1 en 0 1p\nC2 stb 0 .2p\n{'.ic v(xs.ga)=%g v(xs.gc)=0'%v if FIX else ''}\n.ic v(xs.g1)={vdd} v(xs.g0)=0 v(xs.gb)={v} v(gob)={v} v(gox)={v} v(xs.rb)={vdd} v(xs.a1)={vdd} v(xs.k1)={vdd} v(xs.sb)={vdd} v(xs.k4)={vdd} v(xs.g2)=0 v(xs.e)=0 v(xs.run)=0 v(xs.d1)=0 v(xs.d1b)=0 v(xs.a2)=0 v(xs.d2)=0 v(xs.k2)=0 v(xs.d3)=0 v(xs.k3)=0 v(en)=0 v(stb)=0 v(go)=0 v(v09)={v} v(vdda)={vdd}\n.tran 4n {end} 0 4n uic\n.control\nrun\nset wr_singlescale\nwrdata {f}.txt v(go) v(en) v(stb) v(xs.e)\nquit\n.endc\n.end\n"
    open(f+'.spice','w').write(t); os.path.exists(f+'.txt') and os.remove(f+'.txt'); p=subprocess.run([sp.NG,'-b',f+'.spice'],capture_output=True,text=True,cwd=TMP,timeout=500); d=np.loadtxt(f+'.txt',skiprows=1); t,go,en,st,e=d.T
    if t[-1]<end*.99: return co,w,sl,'NOT VALID'
    k=t>1e-6; x=lambda y,l:t[k][np.argmax(y[k]>l)]; s=((en[k][1:]>vdd/2)&(en[k][:-1]<=vdd/2)).sum(); q=((st[k][1:]>vdd/2)&(st[k][:-1]<=vdd/2)).sum(); return co,w,sl,f'go 10-90 % {(x(go,.9*v)-x(go,.1*v))*1e9:.0f} ns, starts {s}, strobes {q}, en after go at half {(x(en,vdd/2)-x(go,v/2))*1e6 if s else np.nan:.2f} us, pulse node {e[k].max():.2f} V'
with cf.ThreadPoolExecutor(int(os.environ.get('NP','6'))) as ex:
    for r in ex.map(one,[(c,w,s) for c in (os.environ['CO_'].split() if 'CO_' in os.environ else CORN) for w in W for s in (1e-7,)]): print(f'{r[0]:5s} wire {r[1]} pF, input edge {r[2]*1e9:.0f} ns | {r[3]}',flush=True)
