"""does a fine time grid around go (MARK in mono.py: a source connected to nothing with a corner every 100 ns) keep the solver from stepping over the edge of go? Sequencer with the real go driver, maximum step free, options of mono.py; without and with the grid. usage: FIX=0|1 t_mark.py [wire pF]"""
import sys,re; A=sys.argv[1:]; sys.argv=['x','.48']; import contextlib,io,os; os.environ['CO_']=' '
import t_goload as G; from t_goload import *
def GRID(x0,n,dt): x=x0+np.arange(n)*dt; return 'Vmk mk 0 pwl(0 0 '+'\n+ '.join(' '.join(f'{a:.10g} {(i+j)%2}' for j,a in enumerate(x[i:i+8])) for i in range(0,n,8))+')\nRmk mk 0 1g'      # as MARK in mono.py
GO0=dict(tt=4.7685e-3,ss=4.712e-3,ff=4.898e-3)
def one2(a):
    import subprocess
    co,grid,st0=a; c,v,vdd,T=G.CORN[co]; g=5e-3+st0; tag=f'mark{int(G.FIX)}_{co}_{int(grid)}_{st0*1e6:.0f}'; end=g+5e-3; f=G.TMP+tag; w=float(A[0]) if A else .48
    t=f"* {tag}\n{lib2(c)}\n.option gmin=1e-15 reltol=1e-4 trtol=5 chgtol=1e-15 abstol=1e-13 method=gear klu cshunt=1e-15\n.temp {T}\n{G.SEQ}\n{G.FI}\nXa in gob v09 fi\nXb gob go v09 fi\nXs go en stb v09 vdda seq\nXp gox go v09 v09 sky130_fd_pr__pfet_01v8 w=1u l=0.5u\nXn gox go 0 0 sky130_fd_pr__nfet_01v8 w=0.42u l=0.5u\nCw go 0 {w}p\nV9 v09 0 {v}\nVd vdda 0 {vdd}\nVi inx 0 pwl(0 0 1m 0 {g+6e-3} {v})\nXa1 inx gx v09 fi\nXa2 gx in v09 fi\nC1 en 0 1p\nC2 stb 0 .2p\n{GRID(GO0[co]-40e-6+st0,int(100e-6/(grid*1e-9)),grid*1e-9) if grid else ''}\n.ic v(gx)={v} v(in)=0\n{'.ic v(xs.ga)=%g v(xs.gc)=0'%v if G.FIX else ''}\n.ic v(xs.g1)={vdd} v(xs.g0)=0 v(xs.gb)={v} v(gob)={v} v(gox)={v} v(xs.rb)={vdd} v(xs.a1)={vdd} v(xs.k1)={vdd} v(xs.sb)={vdd} v(xs.k4)={vdd} v(xs.g2)=0 v(xs.e)=0 v(xs.run)=0 v(xs.d1)=0 v(xs.d1b)=0 v(xs.a2)=0 v(xs.d2)=0 v(xs.k2)=0 v(xs.d3)=0 v(xs.k3)=0 v(en)=0 v(stb)=0 v(go)=0 v(v09)={v} v(vdda)={vdd}\n.tran 1m {end} 0 1m uic\n.control\nrun\nset wr_singlescale\nwrdata {f}.txt v(go) v(en) v(stb) v(xs.e)\nquit\n.endc\n.end\n"
    open(f+'.spice','w').write(t); os.path.exists(f+'.txt') and os.remove(f+'.txt'); p=subprocess.run([sp.NG,'-b',f+'.spice'],capture_output=True,text=True,cwd=G.TMP,timeout=500)
    if not os.path.exists(f+'.txt'): return co,grid,st0,p.stderr[-400:]
    d=np.loadtxt(f+'.txt',skiprows=1); d=d[d[:,0]>1e-3]; t,go,en,st,e=d.T; i=np.argmax(go>.5*v); s=((en[1:]>vdd/2)&(en[:-1]<=vdd/2)).sum(); q=((st[1:]>vdd/2)&(st[:-1]<=vdd/2)).sum(); k=(t>t[i]-1e-6)&(t<t[i]+2e-6); return co,grid,st0,f'end {t[-1]*1e3:.3f} ms, go {t[i]*1e3:.4f} ms, starts {s}, strobes {q}, {len(t)} points, largest step around go {np.diff(t[k]).max()*1e9 if k.sum()>1 else np.nan:.0f} ns, pulse {e.max():.2f} V'
if __name__=='__main__':
    with cf.ThreadPoolExecutor(5) as ex:
        for r in ex.map(one2,[(c,g,s) for c in ('tt','ss','ff') for g in (0,100,150,250) for s in (0,37e-9,71e-9,1.013e-6)]): print(('new ' if G.FIX else 'old '),*r[:2],f'{r[2]*1e6:.0f}',r[3],flush=True)
