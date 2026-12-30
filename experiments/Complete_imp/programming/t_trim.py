"""trim bit: two ReRAM cells hold one bit (one SET, one RESET); a clocked latch reads them once after power-up and then takes no current. Precharge while rd=0, decision at the rising edge of rd. The cells only see a voltage during the decision.
Monte Carlo: every latch transistor gets a random threshold (chip.AVT), cells 30..99 uS against 0.3..3 uS. usage: t_trim.py corner supply runs"""
import sys; co,VD,NR=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]); sys.argv=['x']
from ckt import *; from sp import *; from reram import RRAM,Tf; from chip import AVT; import numpy as np
rng=np.random.default_rng(3); L=[]; bits=[]
def dev(n,d,g_,s,b,t,w,l): L.append(f'V{n} {n}g {g_} {rng.normal(0,AVT[t]/np.sqrt(w*l)):.6f}'); L.append(m(n,d,n+'g',s,b,t,w,l))
for k in range(NR):
    b=int(rng.integers(2)); bits.append(b); hi,lo=np.exp(rng.uniform(np.log(30),np.log(99))),np.exp(rng.uniform(np.log(.3),np.log(3))); ga,gb=(hi,lo) if b else (lo,hi)      # b=1: the left cell conducts -> left output falls
    for s,o,x,g_ in (('a',f'qa{k}',f'qb{k}',ga),('b',f'qb{k}',f'qa{k}',gb)):
        dev(f'N{s}{k}',o,x,f's{s}{k}','0',N,1,.5); dev(f'P{s}{k}',o,x,'vdd','vdd',P,1,.5); L.append(m(f'R{s}{k}',o,'rd','vdd','vdd',P,.42,.5)); L.append(m(f'F{s}{k}',f's{s}{k}','rd',f'r{s}{k}','0',NH if VD>1.5 else N,2,.5)); L.append(m(f'A{s}{k}',f'r{s}{k}','wl',f'm{s}{k}','0',NH,3,.5)); L.append(f'Xr{s}{k} m{s}{k} 0 rram Tf={Tf(g_*1e-6):.4f}'); L.append(f'C{s}{k} {o} 0 5f'); L.append(f'Cr{s}{k} r{s}{k} 0 50f')
W=' '.join(f'v(qa{k}) v(qb{k}) v(ra{k}) v(rb{k})' for k in range(NR))
n=f"* trim\n{lib(co)}\n{INC(co)}\n.option gmin=1e-15 reltol=1e-3 abstol=1e-13 method=gear itl4=100\n.temp 27\n{RRAM}\nVdd vdd 0 pwl(0 0 100n {VD})\nVw wl 0 pwl(0 0 100n 1.8)\nVrd rd 0 pwl(0 0 400n 0 420n {VD})\n"+'\n'.join(L)+f"\n.tran 1n 3u uic\n.control\nrun\nset wr_singlescale\nwrdata @OUT@ {W} i(Vdd)\nquit\n.endc\n.end\n"
d=run(f'trim_{co}_{VD}',n,timeout=110); t=d[:,0]*1e9; D=d[:,1:]; f=D[-1]; ok=sum(int((f[4*k]<.1*VD and f[4*k+1]>.9*VD)==bool(b) and (f[4*k+1]<.1*VD or f[4*k]<.1*VD)) for k,b in enumerate(bits)); vm=max(D[:,4*k+j].max() for k in range(NR) for j in (2,3)); i=t>380; q=[t[i][np.argmax(abs(D[i,4*k]-D[i,4*k+1])>.8*VD)]-410 for k in range(NR)]
over=[np.trapezoid(D[:,4*k+j]>.3,t) for k in range(NR) for j in(2,3)]; print(f'{co} {VD} V: {ok} of {NR} bits read correctly, decision after {max(q):.0f} ns at most, highest voltage on a cell {vm:.2f} V, longer than 0.3 V for {max(over):.0f} ns, current afterwards {-f[-1]/NR*1e12:.2f} pA per bit')
