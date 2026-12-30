"""start input of the sequencer with threshold errors: random shift in the gate of every transistor of driver, input inverters and pulse generator (Q0a to Q6), sigma = A_vt/sqrt(W*L) with 5.5 mV um (NFET, PFET 0.5 um) as in the ten-chip model, times 1.5 to cover the short PFETs. Slow corner 37 and 20 C and typical, 0.48 pF. usage: t_seqmm.py n"""
import sys,os; N_=int(sys.argv[1]); sys.argv=['x']; os.environ.update(CO_=' ',FIX='1'); import t_goload as G; from t_goload import *; rg=np.random.default_rng(7)
def shiftg(txt,rg,names):      # a voltage source in series with the gate
    o=[]
    for l in txt.split('\n'):
        w=l.split()
        if l[:1]=='X' and 'fet' in l and (names is None or re.match(names,w[0])):
            W,L=(float(re.search(q+r'=([\d.]+)',l)[1]) for q in ('w','l')); s=1.5*5.5e-3/np.sqrt(W*L)*rg.standard_normal(); g=w[2]; w[2]=f'{g}_{w[0]}'; o+=[f'V{w[0]} {w[2]} {g} {s:.6f}',' '.join(w)]
        else: o.append(l)
    return '\n'.join(o)
def one3(a):
    import subprocess
    co,k=a; r=np.random.default_rng([k,hash(co)%1000 if 0 else len(co)]); c,v,vdd,T=G.CORN[co]; g=2e-6; w=.48; tag=f'seqmm_{co}_{k}'; end=45e-6; f=G.TMP+tag; S=shiftg(G.SEQ,r,r'XQ'); inv=shiftg(f'XdP go gob v09 v09 sky130_fd_pr__pfet_01v8 w=1u l=0.5u\nXdN go gob 0 0 sky130_fd_pr__nfet_01v8 w=0.42u l=0.5u',r,None)
    t=f"* {tag}\n{lib2(c)}\n.option gmin=1e-15 reltol=1e-4 trtol=5 chgtol=1e-16 abstol=1e-13 method=gear klu cshunt=1e-15\n.temp {T}\n{S}\n{G.FI}\nXa in gob v09 fi\n{inv}\nXs go en stb v09 vdda seq\nCw go 0 {w}p\nV9 v09 0 {v}\nVd vdda 0 {vdd}\nVi in 0 pwl(0 0 {g} 0 {g+1e-7} {v})\nC1 en 0 1p\nC2 stb 0 .2p\n.ic v(xs.ga)={v} v(xs.gc)=0 v(xs.g1)={vdd} v(xs.g0)=0 v(xs.gb)={v} v(gob)={v} v(xs.rb)={vdd} v(xs.a1)={vdd} v(xs.k1)={vdd} v(xs.sb)={vdd} v(xs.k4)={vdd} v(xs.g2)=0 v(xs.e)=0 v(xs.run)=0 v(xs.d1)=0 v(xs.d1b)=0 v(xs.a2)=0 v(xs.d2)=0 v(xs.k2)=0 v(xs.d3)=0 v(xs.k3)=0 v(en)=0 v(stb)=0 v(go)=0 v(v09)={v} v(vdda)={vdd}\n.tran 10n {end} 0 10n uic\n.control\nrun\nset wr_singlescale\nwrdata {f}.txt v(go) v(en) v(stb) v(xs.e)\nquit\n.endc\n.end\n"
    open(f+'.spice','w').write(t); os.path.exists(f+'.txt') and os.remove(f+'.txt'); subprocess.run([sp.NG,'-b',f+'.spice'],capture_output=True,text=True,cwd=G.TMP,timeout=900); d=np.loadtxt(f+'.txt',skiprows=1); os.remove(f+'.txt'); os.remove(f+'.spice'); t,go,en,st,e=d.T; assert t[-1]>end*.99; k=t>1e-6; n=lambda y:int(((y[k][1:]>vdd/2)&(y[k][:-1]<=vdd/2)).sum()); return co,n(en),n(st),e[k].max()
if __name__=='__main__':
    with cf.ThreadPoolExecutor(int(os.environ.get('NP','2'))) as ex: R=list(ex.map(one3,[(c,k) for c in ('ss','ss20','tt') for k in range(N_)]))
    for c in ('ss','ss20','tt'): q=[r for r in R if r[0]==c]; print(c,len(q),'chips, one start and one strobe in',sum(r[1]==1 and r[2]==1 for r in q),'| start pulse, V: smallest %.2f, mean %.2f, spread %.3f'%(min(r[3] for r in q),np.mean([r[3] for r in q]),np.std([r[3] for r in q])),flush=True)
