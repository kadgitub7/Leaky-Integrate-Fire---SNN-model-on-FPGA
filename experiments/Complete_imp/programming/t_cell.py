"""SET and RESET of one cell exactly as wired in the array (row - access transistor - ReRAM - column), dynamic PDK model, one 1 us pulse. SET: row high, column 0: the transistor is a source follower and limits the voltage at the cell. RESET: column high, row 0: the transistor has its full gate voltage.
usage: t_cell.py corner"""
import sys,os; A=sys.argv[1:] or ['tt']; sys.argv=['x']; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','classifier_v2'))
from cells import *; from sp import *; from reram import *
co=A[0]; RD=RRAM_DYN.replace(f"sinh(v(te,be)/{K['Vref']})",f"sinh(max(-8,min(8,v(te,be)/{K['Vref']})))")
VR=2.8
def cell(i,g0,row,col,vg,tp=1e-6):   # one cell with its own sources
    P=lambda n,v:f'V{n}{i} {n}{i} 0 pwl(0 0 .2u 0 .22u {v} {.22e-6+tp:.4g} {v} {.24e-6+tp:.4g} 0)'
    return f"Vg{i} g{i} 0 pwl(0 0 .1u 0 .12u {vg} {.3e-6+tp:.4g} {vg} {.32e-6+tp:.4g} 0)\n{P('r',row)}\n{P('k',col)}\n{m(f'a{i}',f'r{i}',f'g{i}',f'm{i}','0',NH,3,.5)}\nX{i} m{i} k{i} x{i} rram_dyn Tf0={Tf(g0*1e-6):.4f}"
def batch(L,name):
    n=f"* cells\n{lib(co)}\n.option gmin=1e-14 reltol=1e-4 abstol=1e-12 vntol=1e-6 method=gear itl4=100\n.temp 27\n{RD}\n"+'\n'.join(cell(i,*a) for i,a in enumerate(L))+f"\n.tran 2n 1.6u 0 4n uic\n.control\nrun\nset wr_singlescale\nwrdata @OUT@ {' '.join(f'v(x{i})' for i in range(len(L)))}\nquit\n.endc\n.end\n"
    d=run(name,n,timeout=300); assert d[-1,0]>1.55e-6; return G0(d[-1,1:])*1e6
def safe(L,name):   # the solver may give up on one cell of a group: then one by one
    try: return batch(L,name)
    except Exception:
        def one(i):
            try: return batch([L[i]],f'{name}_{i}')[0]
            except Exception: return np.nan
        from concurrent.futures import ThreadPoolExecutor as E
        return np.array(list(E(2).map(one,range(len(L)))))
if __name__=='__main__':
    w=A[1]
    if w=='set':
        VG=np.arange(2.8,4.61,.1); print(co,'SET, 1 us; gate',VG.round(1))
        for g0 in (.3,3):
            for vs in (2.6,3.0): print(f'  from {g0} uS, row {vs} V ->',safe([(g0,vs,0,g) for g in VG],f'pcell_set_{co}_{g0}_{vs}').round(2),flush=True)
    else:
        VC=np.arange(.8,2.41,.1); print(co,'RESET, gate 3.3 V; column',VC.round(1))
        for g0 in (40,10): print(f'  from {g0} uS ->',safe([(g0,0,v,3.3) for v in VC],f'pcell_rst_{co}_{g0}').round(2),flush=True)
