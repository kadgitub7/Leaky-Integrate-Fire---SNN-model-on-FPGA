"""SKY130 ReRAM cell for ngspice, from sky130_fd_pr_reram__reram_cell.va (same equations and constants).
rram_dyn: full compact model, filament thickness is a state (node x, in nm) and self-heating is included (tau_th = 0.23 ns is solved as steady state).
rram:     read model, filament fixed at Tf nm. Valid because reading does not move the filament (checked in t_reram.py)."""
import numpy as np
K=dict(Ik1=6.14e-5,Tox=5.,Tref=4.7249,Vref=.43); DT=K['Tox']-K['Tref']
RRAM=f'''.subckt rram te be Tf=3.3
B1 te be I={K['Ik1']}*exp(-(5-Tf)/{DT:.4f})*sinh(max(-8,min(8,v(te,be)/{K['Vref']})))
.ends rram'''   # the +-3.4 V bound only stops solver trial steps from overflowing sinh
RRAM_DYN=f'''.subckt rram_dyn te be x Tf0=3.3
B1 te be I={K['Ik1']}*exp(-(5-v(x))/{DT:.4f})*sinh(v(te,be)/{K['Vref']})
Bt t 0 V=300+min(abs(v(te,be)*i(B1))*{0.23e-9/3.1825e-16:.5g},2000)
Bg gm 0 V=16.5-1.25*(5-v(x))^3
Bx 0 xi I=1.5e2*1e9*1e-9*(exp((-1.501+v(gm)*0.05*v(te,be))/(8.617333e-5*v(t)))-exp((-1.5-v(gm)*0.05*v(te,be))/(8.617333e-5*v(t))))*((v(xi)<4.9)||(v(te,be)<0))*((v(xi)>3.3)||(v(te,be)>0))
Cx xi 0 1n
Rx xi 0 1e15
Bx2 x 0 V=min(max(v(xi),3.3),4.9)
.ic v(xi)={{Tf0}}
.ends rram_dyn'''   # d(x[nm])/dt = 150 m/s * 1e9 nm/m * (...); C = 1n so I = 150*(...) A
def G0(Tf): return K['Ik1']*np.exp(-(5-Tf)/DT)/K['Vref']      # small-signal conductance of the bare device [S]
def Tf(G): return 5+DT*np.log(np.asarray(G)*K['Vref']/K['Ik1'])
