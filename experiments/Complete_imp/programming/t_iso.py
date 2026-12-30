"""switches of the programming circuit on their own. on: resistance of the isolation switch in normal use (gate 1.8 V); off: voltage that reaches the amplifier side and leakage with 2.8 V on the row; bus switches while programming (4.5 V). usage: t_iso.py corner"""
import sys; co=sys.argv[1]; sys.argv=['x']
from ckt import *; from sp import *; import numpy as np
V=[.15,.3,.45,.6,.75]; L=[]; P=[]
for i,v in enumerate(V): L+=[f'Va{i} a{i} 0 {v}',f'Ib{i} b{i} a{i} 20u',*nat(f'I{i}',f'b{i}','g',f'a{i}',4)]; P.append(f'v(b{i})-v(a{i})')      # current of 20 uA into b
L+=['Vr r 0 2.8','Rz z 0 10g',*nat('Z','r','0','z',4)]
L+=['Vp vpp 0 4.5','Vs s 0 4.5']+sum([[f'Vc{i} c{i} 0 {v}',f'Ic{i} d{i} c{i} 400u']+tg(f'T{i}',f'd{i}',f'c{i}','s','0',20,40) for i,v in enumerate((0,1.0,1.8,2.8))],[])
n=f"* iso\n{lib(co)}\n{INC(co)}\n.option gmin=1e-15 reltol=1e-4\n.temp 27\nVg g 0 {1.71 if co=='ss' else 1.8}\n"+'\n'.join(L)+"\n.control\nop\nset wr_singlescale\nlet o=v(z)\nwrdata @OUT@ "+' '.join(f'v(b{i}) v(a{i})' for i in range(5))+' v(z) i(Vr) '+' '.join(f'v(d{i}) v(c{i})' for i in range(4))+"\nquit\n.endc\n.end\n"
d=run('iso_'+co,n,timeout=100)[0][1:]; print(co,'isolation on, ohm at',V,((d[0:10:2]-d[1:10:2])/20e-6).round(0),'| off: amplifier side %.3f V, row current %.2g A'%(d[10],-d[11]),'| bus switch ohm at 0 1 1.8 2.8 V',((d[12::2]-d[13::2])/400e-6).round(0))
