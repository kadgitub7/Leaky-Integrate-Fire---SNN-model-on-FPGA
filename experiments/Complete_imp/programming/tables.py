"""current of the array's access transistor (NFET 5 V, 3/0.5) as used while programming and reading, from the PDK models. usage: tables.py corner -> results/access_<corner>.npz
set: row at VS (drain), middle node = source;  rst: middle node = drain, row at 0;  rd: gate 1.8 V, row at 0.15 V, middle node = source"""
import sys,os; co=sys.argv[1]; sys.argv=['x']; H_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H_,'..','classifier_v2'))
from cells import *; from sp import *; import numpy as np
def table(name,row,gate,lo,hi,sgn):
    n=f"* t\n{lib(co)}\n.option gmin=1e-14\n.temp 27\nVg g 0 {gate}\nVr r 0 {row}\nVm k 0 0\n{m('a','r','g','k','0',NH,3,.5)}\n.control\ndc Vm {lo} {hi} .01\nset wr_singlescale\nwrdata @OUT@ i(Vm)\nquit\n.endc\n.end\n"
    d=run(f'acc_{co}_{name}',n,timeout=60); return d[:,0],sgn*d[:,1]
o={}
for vg in (3.3,3.6,4.0): o[f'set_{vg}'],o[f'iset_{vg}']=table(f'set{vg}',2.8,vg,0,2.8,1)
for vg in (3.3,4.0): o[f'rst_{vg}'],o[f'irst_{vg}']=table(f'rst{vg}',0,vg,0,3,-1)
o['rd'],o['ird']=table('rd',.15,1.8,0,.15,1)
np.savez(f'{H_}/results/access_{co}.npz',**o); print(co,{k:float(np.abs(v).max()*1e6) for k,v in o.items() if k[0]=='i'})
