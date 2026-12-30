"""gate-source voltage of candidate mirror loads at the detector's currents, all corners: standard and low-threshold PFET. A load must leave the input pair enough drain voltage in the slow corner and must still be on (Vsg > ~0.1 V, current >> junction leakage) in the fast, warm one"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','Complete_imp','feature_extractor')); sys.argv=['x']
from fx import *; from concurrent.futures import ThreadPoolExecutor
DEV=[('sky130_fd_pr__pfet_01v8',5,8,5),('sky130_fd_pr__pfet_01v8_lvt',5,8,5),('sky130_fd_pr__pfet_01v8_lvt',5,8,1),('sky130_fd_pr__pfet_01v8_lvt',4,20,1),('sky130_fd_pr__pfet_01v8_lvt',2,20,1),('sky130_fd_pr__pfet_01v8_lvt',2,40,1),('sky130_fd_pr__pfet_01v8_lvt',1,40,1)]
def go(a):
    co,T=a; L=[]; q=[]
    for i,(d,w,l,m_) in enumerate(DEV):
        for j,I in enumerate((1e-12,5e-12,16e-12,150e-12,3e-9)): L.append(f'X{i}_{j} g{i}_{j} g{i}_{j} vdd vdd {d} w={w}u l={l}u'+(f' mult={m_}' if m_>1 else '')+f'\nI{i}_{j} g{i}_{j} 0 {I}'); q.append(f'v(g{i}_{j})')
    d=run(f'load_{co}_{T}',f"* load\n{lib(co)}\n.option gmin=1e-16 abstol=1e-16 reltol=1e-5\n.temp {T}\nVdd vdd 0 .9\n"+'\n'.join(L)+f"\n.control\nset wr_singlescale\nop\nwrdata @OUT@ {' '.join(q)}\nquit\n.endc\n.end\n",full=False,timeout=300); v=.9-np.atleast_2d(d)[0,1:]; return co,T,v.reshape(len(DEV),-1)
if __name__=='__main__':
    for co,T,v in ThreadPoolExecutor(4).map(go,[('ss',20),('tt',37),('ff',45),('sf',37),('fs',37)]):
        print(co,T,'| Vsg mV at 1, 5, 16, 150 pA, 3 nA')
        for (d,w,l,m_),r in zip(DEV,v): print('   ',d[15:].ljust(14),f'{w}/{l} x{m_}'.ljust(9),(r*1e3).round(0))
