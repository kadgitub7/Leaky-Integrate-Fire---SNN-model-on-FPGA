"""window of the amplifier quick restore, v9 against v10: slow average of the output (node lp) swept 20 mV/s up and down, with the real window comparators and logic; reports lp - vr where rs switches on. The two amplifiers share this circuit. usage: t_rs.py -> results/restore_window.txt"""
import sys; sys.argv=['x','none']
import build10 as B,os,re,numpy as np; os.chdir(B.FXD); sys.path.insert(0,os.path.join(B.FXD,'..','classifier_v2'))
from sp import *; from fx import DIO; from concurrent.futures import ThreadPoolExecutor as E
def sub(t,n): return re.search(rf'(?ms)^\.subckt {n} .*?^\.ends.*?$',t)[0]
def one(a):
    f,s,co,vd,side=a; t=open(f'spice/ecg_system_{f}.spice',encoding='utf8').read(); q=sub(t,s); q='\n'.join(l for l in q.split('\n') if not re.match(r'X(M|L|C|R|Pt|Ip|S)',l)).replace('.ends',f'Vrp rp vss 0\nVlp lp vr dc 0\n.ends')
    net=f"""* restore window
{lib(co)}
.option gmin=1e-16 reltol=1e-4 abstol=1e-16
.temp 37
Vdd vdd 0 {vd}
I0 0 vb 95p
{DIO}
{chr(10).join(sub(t,c) for c in('smt','nor2','nand2','inv'))}
{q}
Xa 0 0 {'e' if s=='fe9' else 'e'} por rs vb vdd 0 {s}
Vlin c 0 pwl(0 0 1 {side*.3})
Bc xa.lpx 0 V=v(c)
.ic v(rs)=0 v(vb)=.3
.control
set wr_singlescale
tran 1m 1 uic
wrdata @OUT@ v(c) v(rs) v(xa.vr) v(xa.hi) v(xa.lo)
.endc
.end
"""
    net=net.replace('Vlp lp vr dc 0','Elp lp vr c0 0 1').replace('.subckt '+s,'.subckt '+s).replace('Elp lp vr c0 0 1',f'Vlp lp vr pwl(0 0 4 0 14 {side*.2})').replace('tran 1m 1 uic','tran 20m 14 uic').replace(f'Vlin c 0 pwl(0 0 1 {side*.3})\nBc xa.lpx 0 V=v(c)\n',f'Vlin c 0 pwl(0 0 4 0 14 {side*.2})\n')
    d=run(f'rsw{os.getpid()}_{f}_{s}_{co}_{side}',net); t_=d[:,0]; assert t_[-1]>13.9; i=(t_>3.9)&(d[:,2]>vd/2); return a,d[np.argmax(i),1]*1e3 if i.any() else None,d[np.searchsorted(t_,3.9),3]*1e3
J=[(f,s,co,vd,side) for s in('fe9',) for co,vd in(('tt',.879),('ss',.83),('ff',.974)) for f in('weights_v2','v10') for side in(1,-1)]
with E(4) as e: R={a:(w,v) for a,w,v in e.map(one,J)}
for s in('fe9',):
    for co,vd in(('tt',.879),('ss',.83),('ff',.974)): print(s,co,*(f"{'v9 ' if f!='v10' else 'v10'} vr {R[f,s,co,vd,1][1]:.0f} mV, restores at {R[f,s,co,vd,1][0]} / {R[f,s,co,vd,-1][0]} mV |" for f in('weights_v2','v10')),flush=True)
