"""does the sequencer of the classifier start for every slope of go, and does a coarse time step of the simulator lose the start? sequencer alone (cell seq of the final netlist), load 1 pF on en, 0.2 pF on stb. usage: t_seqedge.py"""
import os,re,sys,numpy as np,concurrent.futures as cf; os.environ.setdefault('TRIG','first'); os.environ['NOCLS']='1'
from fx import *; from t_ref import lib2
import sp
n=open('spice/ecg_system_v10.spice').read(); SEQ=re.search(r'(?ms)^\.subckt seq .*?^\.ends',n)[0]; TMP=os.environ['TEMP'].replace('\\','/')+'/clf2/'
CORN=dict(tt=('tt',.879,1.8,37),ss=('ss',.83,1.71,37),ff=('ff',.974,1.98,37),sf=('sf',.871,1.8,37),fs=('fs',.885,1.8,37),ss20=('ss',.83,1.71,20),ff45=('ff',.974,1.98,45))
def run(a):
    co,tr,coarse=a; c,v,vdd,T=CORN[co]; g=2e-6; tag=f'seqedge_{co}_{tr*1e9:.0f}_{int(coarse)}'
    end=g+tr+12e-6; step='.tran 400n %g 0 400n uic'%end if coarse else '.tran 2n %g 0 %g uic'%(end,2e-9 if tr<2e-5 else 1e-8)
    go=f'Vgo go 0 pwl(0 0 {g} 0 {g+tr} {v})' if not coarse else f'Vgo go 0 pwl(0 0 {g} 0 {g+tr} {v})'
    t=f"* {tag}\n{lib2(c)}\n.option gmin=1e-15 reltol={'1e-1 trtol=1e4 chgtol=1 abstol=1e-9' if coarse else '1e-4 trtol=5 chgtol=1e-16 abstol=1e-13'} method=gear klu cshunt=1e-15\n.temp {T}\n{SEQ}\nXs go en stb v09 vdda seq\nV9 v09 0 {v}\nVd vdda 0 {vdd}\n{go}\nC1 en 0 1p\nC2 stb 0 .2p\n.ic v(xs.g1)={vdd} v(xs.g0)=0 v(xs.gb)={v} v(xs.rb)={vdd} v(xs.a1)={vdd} v(xs.k1)={vdd} v(xs.sb)={vdd} v(xs.k4)={vdd} v(xs.g2)=0 v(xs.e)=0 v(xs.run)=0 v(xs.d1)=0 v(xs.d1b)=0 v(xs.a2)=0 v(xs.d2)=0 v(xs.k2)=0 v(xs.d3)=0 v(xs.k3)=0 v(xs.sx)=0 v(en)=0 v(stb)=0 v(go)=0 v(v09)={v} v(vdda)={vdd}\n{step}\n.control\nrun\nset wr_singlescale\nwrdata {TMP}{tag}.txt v(go) v(en) v(stb) v(xs.e) v(xs.g2)\nquit\n.endc\n.end\n"
    f=TMP+tag; open(f+'.spice','w').write(t); os.path.exists(f+'.txt') and os.remove(f+'.txt'); import subprocess; p=subprocess.run([sp.NG,'-b',f+'.spice'],capture_output=True,text=True,cwd=TMP,timeout=500)
    if not os.path.exists(f+'.txt'): return co,tr,coarse,'FAILED '+(p.stdout+p.stderr)[-300:]
    d=np.loadtxt(f+'.txt',skiprows=1); t,go,en,st,e,g2=d.T
    if t[-1]<end*.99: return co,tr,coarse,f'NOT VALID, stopped at {t[-1]*1e6:.3f} us '+' '.join(x for x in (p.stdout+p.stderr).split('\n') if 'too small' in x or 'rror' in x)[:200]
    h=vdd/2; k=np.where((en[1:]>h)&(en[:-1]<=h)&(t[1:]>1e-6))[0]; q=np.where((en[1:]<=h)&(en[:-1]>h)&(t[1:]>1e-6))[0]; s=np.where((st[1:]>h)&(st[:-1]<=h)&(t[1:]>1e-6))[0]
    return co,tr,coarse,f"starts {len(k)}, strobes {len(s)}, awake {(t[q[0]]-t[k[0]])*1e6 if len(k) and len(q) else np.nan:.2f} us, pulse node up to {e[t>1e-6].max():.2f} V, largest step {np.diff(t[t>1e-6]).max()*1e9:.0f} ns"
if __name__=='__main__':
    J=[(c,x,False) for c in CORN for x in ([float(q)*1e-6 for q in sys.argv[1:]] or (1e-8,1e-7,1e-6,2e-6,3e-6,5e-6,7e-6,1e-5,2e-5,5e-5,1e-4))]+[('tt',1e-7,True)]
    with cf.ThreadPoolExecutor(6) as ex:
        for r in ex.map(run,J): print(f'{r[0]:5s} go rises in {r[1]*1e9:8.0f} ns {"COARSE" if r[2] else "fine  "} | {r[3]}',flush=True)
