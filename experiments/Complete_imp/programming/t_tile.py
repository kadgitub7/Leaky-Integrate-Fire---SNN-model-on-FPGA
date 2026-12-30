"""3 rows x 2 columns with the real switches (ckt.py), dynamic ReRAM model. SET then RESET of cell (0,0), then of cell (1,1); the other four cells hold 2, 10, 40 and 10 uS and must not change. usage: t_tile.py corner [reset voltage]"""
import sys; co=sys.argv[1]; VR=float((sys.argv+['1.45'])[2]) if len(sys.argv)>2 else 1.45; sys.argv=['x']
from ckt import *; from sp import *; from reram import *; import numpy as np
RD=RRAM_DYN.replace(f"sinh(v(te,be)/{K['Vref']})",f"sinh(max(-7,min(7,v(te,be)/{K['Vref']})))").replace('*0.05*v(te,be)','*0.05*max(-3,min(3,v(te,be)))').replace('(5-v(x))','(5-max(3.2,min(5,v(x))))'); assert RD.count('max(-3')==2 and RD.count('max(3.2')==2      # bounds only stop solver trial steps from overflowing: the cell never sees more than 3 V
g0=np.array([[.32,10],[2,.32],[40,10]]); VS,GS,GR,PP=2.8,3.6,3.3,4.5; ops=[('set',0,0),('rst',0,0),('set',1,1),('rst',1,1)]; P=1.6; t0=.4
def slow(o): return o
def pw(f,z=0.):      # one level per operation, back to z in between
    o=[(0,z)]
    for k,q in enumerate(ops): a=t0+k*P; v=f(*q); o+=[(a+.1,z),(a+.15,v),(a+1.15,v),(a+1.2,z)]
    return 'pwl('+' '.join(f'{x:.3f}u {y}' for x,y in o)+')'
def lv(f):      # select lines change between the pulses
    o=[(0,0),(.05,0),(.15,f(*ops[0]))]
    for k,q in enumerate(ops[1:],1): a=t0+k*P; o+=[(a-.05,f(*ops[k-1])),(a-.03,f(*q))]
    return 'pwl('+' '.join(f'{x:.3f}u {y}' for x,y in o)+')'
L=[f'Vpp vpp 0 pwl(0 0 .1u {PP})',f'Vprog prog 0 pwl(0 0 .1u {PP})','Vrs rs 0 '+pw(lambda a,r,c:VS if a=='set' else 0),'Vru ru 0 '+pw(lambda a,r,c:0 if a=='set' else VR),'Vcs cs 0 '+pw(lambda a,r,c:0 if a=='set' else VR),'Vwl vwl 0 '+lv(lambda a,r,c:GS if a=='set' else GR)]
for i in range(3): L+=[f'Vr{i} sr{i} 0 '+lv(lambda a,r,c:PP if r==i else 0),f'Xr{i} drv{i} r{i} sr{i} prog rs ru vpp vpp rowsw',f'Rd{i} drv{i} 0 10meg',f'Cr{i} r{i} 0 100f']
for j in range(2): L+=[f'Vc{j} sc{j} 0 '+lv(lambda a,r,c:PP if c==j else 0),f'Xc{j} c{j} wl{j} sc{j} prog cs vpp vwl vpp colsw',f'Cc{j} c{j} 0 100f']
L+=sum([[m(f'a{i}{j}',f'r{i}',f'wl{j}',f'm{i}{j}','0',NH,3,.5),f'Xm{i}{j} m{i}{j} c{j} x{i}{j} rram_dyn Tf0={Tf(g0[i,j]*1e-6):.4f}'] for i in range(3) for j in range(2)],[])
T=t0+4*P; W=[f'v(x{i}{j})' for i in range(3) for j in range(2)]+[f'v(drv{i})' for i in range(3)]+['v(r0)','v(c0)','v(wl0)','v(m00)']
n=f"* tile\n{lib(co)}\n{INC(co)}\n.option gmin=1e-14 reltol=1e-3 abstol=1e-12 vntol=1e-6 method=gear itl4=200 cshunt=1e-15 klu\n.temp 27\n{RD}\n{subckts()}\n"+'\n'.join(L)+f"\n.tran 2n {T}u 0 5n uic\n.control\nrun\nset wr_singlescale\nwrdata @OUT@ {' '.join(W)}\nquit\n.endc\n.end\n"
d=run('tile_'+co,n,timeout=110); t=d[:,0]*1e6; assert t[-1]>T-.05,t[-1]; at=lambda q:np.array([np.interp(q,t,d[:,k+1]) for k in range(6)]); G=lambda q:(G0(at(q))*1e6).round(2)
print(co,f'reset {VR} V | uS of cells (row,col) 00 01 10 11 20 21\n  start',G(.3)); [print('  after',o,G(t0+k*P+1.4)) for k,o in enumerate(ops)]
print('  largest change of the four cells that are not addressed: %.4f %%'%(100*max(abs(G0(at(T-.1))[k]/G0(at(.3))[k]-1) for k in (1,2,4,5))),'| amplifier outputs: highest %.3f V at %.2f us, after switch-on %.3f V'%(d[:,7:10].max(),t[d[:,7:10].max(1).argmax()],d[t>.3,7:10].max()))
