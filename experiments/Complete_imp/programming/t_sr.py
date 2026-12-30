"""shift register of the programming circuit (5 V static flip-flops): a single 1 is shifted through four stages, 5 MHz clock, at VPP 4.5 V and at 1.8 V; supply current at rest. usage: t_sr.py corner"""
import sys; co=sys.argv[1]; sys.argv=['x']
from ckt import *; from sp import *; import numpy as np
for v in (4.5,1.8):
    L=[f'X{i} q{i} ck q{i+1} vpp pdff' for i in range(4)]; T=1.6
    n=f"* sr\n{lib(co)}\n{INC(co)}\n.option gmin=1e-15 reltol=1e-3 abstol=1e-13 method=gear itl4=100\n.temp 27\n{dff()}\n"+'\n'.join(L)+f"\nVp vpp 0 pwl(0 0 50n {v})\nVd q0 0 pwl(0 0 .32u 0 .33u {v} .52u {v} .53u 0)\nVc ck 0 pulse(0 {v} .2u 5n 5n 95n 200n 7)\n.tran 2n {T}u uic\n.control\nrun\nset wr_singlescale\nwrdata @OUT@ v(q1) v(q2) v(q3) v(q4) i(Vp)\nquit\n.endc\n.end\n"
    d=run(f'sr_{co}_{v}',n,timeout=100); t=d[:,0]*1e6; S=[[int(np.interp(.29+.2*k,t,d[:,j])>v/2) for j in range(1,5)] for k in range(7)]; print(co,v,'V: outputs after each clock',S,'supply current at rest %.2g A'%-np.median(d[t>1.59,5]))
