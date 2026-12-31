"""delay trim as a circuit: base of 13 mirror legs plus groups of 1, 2, 4, 8 legs, each switched on by one PFET (pin low = on). DC: current of a delay-cell source (0.42/40, two in parallel) against the same number of legs drawn as one fixed device; every code in every corner. -> results/legs.txt"""
from fx import *; import sp
C=dict(tt=('tt',.879,37,88),ss=('ss',.830,37,92),ff=('ff',.974,37,117),sf=('sf',.871,37,101),fs=('fs',.885,37,96),ss20=('ss',.830,20,85),ff45=('ff',.974,45,127))      # supply, temperature, bias current pA (corner.py, t_code2.py)
PF,NF='sky130_fd_pr__pfet_01v8','sky130_fd_pr__nfet_01v8'
def cell(k,n,sw,v):
    L=[f'Xa{k} p{k} vb 0 0 {NF} w=0.42u l=80u mult=16',f'Xo{k} m{k} p{k} vdd vdd {PF} w=0.42u l=40u mult=2',f'Vm{k} m{k} 0 .1']
    if not sw: return L+[f'Xb{k} p{k} p{k} vdd vdd {PF} w=0.42u l=80u mult={n}']
    L+=[f'Xb{k} p{k} p{k} vdd vdd {PF} w=0.42u l=80u mult=13']
    for j in range(4): on=(n-13)>>j&1; L+=[f'Xl{k}_{j} s{k}_{j} p{k} vdd vdd {PF} w=0.42u l=80u mult={2**j}',f'Xw{k}_{j} p{k} {"0" if on else "vdd"} s{k}_{j} vdd {PF} w=0.42u l=1u']
    return L
if __name__=='__main__':
    for co,(c,v,T,I) in C.items():
        N=list(range(13,29)); L=sum([cell(f'{n}{"s" if s else "f"}',n,s,v) for n in N for s in (0,1)],[]); q=[f'i(vm{n}{x})' for n in N for x in 'fs']+['v(vb)','v(p15f)']
        d=run(f'legs_{co}',f"* legs\n{lib(c)}\n.option gmin=1e-16 abstol=1e-16 reltol=1e-5 itl1=1000\n.temp {T}\nV9 vdd 0 {v}\nIb 0 vb {I}p\n{DIO}\n"+'\n'.join(L)+f"\n.control\nset wr_singlescale\nop\nwrdata @OUT@ {' '.join(q)}\nquit\n.endc\n.end\n",full=False,timeout=600); d=np.atleast_2d(d)[0,1:]; f,s=d[0:32:2]*1e12,d[1:32:2]*1e12
        print(f'{co:5s} delay source with 13, 15, 18, 24, 28 fixed legs {np.round(f[[0,2,5,11,15]],2)} pA | switched against fixed, all 16 codes: {100*(s/f-1).min():+.2f} to {100*(s/f-1).max():+.2f} %, code by code {np.round(100*(s/f-1),1)}',flush=True)
