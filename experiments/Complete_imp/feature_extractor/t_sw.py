"""sampling switch of the extractor: conductance while on (worst corner) and leakage while off, standard against low-threshold PFET. usage: t_sw.py"""
import sys,os; sys.argv=['x']; sys.path.insert(0,'../classifier_v2')
from sp import *; import numpy as np; from concurrent.futures import ThreadPoolExecutor as E
S={'std n+p .42/.5':('nfet_01v8',.42,.5,'pfet_01v8',.42,.5),'lvt p .42/.5':('nfet_01v8',.42,.5,'pfet_01v8_lvt',.42,.5),'lvt p .42/1':('nfet_01v8',.42,.5,'pfet_01v8_lvt',.42,1),'lvt p .42/2':('nfet_01v8',.42,.5,'pfet_01v8_lvt',.42,2)}
V=np.arange(.25,.71,.05)
def go(a):
    co,vd,T,k=a; n,wn,ln,p,wp,lp=S[k]; L=[]
    for i,v in enumerate(V):      # on: 10 mV across it; off: worst neighbour, the other side 0.15 V away in both directions
        for tag,g,gb,dv in (('n',vd,0,.01),('f',0,vd,.15),('h',0,vd,-.15)): L+=[f'Va{tag}{i} a{tag}{i} 0 {v}',f'Vb{tag}{i} b{tag}{i} 0 {v+dv}',f'Vg{tag}{i} g{tag}{i} 0 {g}',f'Vh{tag}{i} h{tag}{i} 0 {gb}',f'XN{tag}{i} b{tag}{i} g{tag}{i} a{tag}{i} 0 sky130_fd_pr__{n} w={wn}u l={ln}u',f'XP{tag}{i} b{tag}{i} h{tag}{i} a{tag}{i} vdd sky130_fd_pr__{p} w={wp}u l={lp}u']
    net=f"* sw\n{lib(co)}\n.option gmin=1e-18 reltol=1e-4 abstol=1e-18\n.temp {T}\nVdd vdd 0 {vd}\n"+'\n'.join(L)+"\n.control\nop\nset wr_singlescale\nwrdata @OUT@ "+' '.join(f'i(Va{t}{i})' for t in 'nfh' for i in range(len(V)))+"\nquit\n.endc\n.end\n"
    d=run(f'sw_{co}_{T}_{abs(hash(k))%9999}',net,timeout=100).ravel(); d=d[-3*len(V):]; return co,vd,T,k,d
J=[(c,v,T,k) for c,v,T in (('ss',.83,20),('sf',.85,20),('tt',.879,37),('ff',.974,45)) for k in S]
print('node voltage, V',V.round(2))
for co,vd,T,k,d in E(2).map(go,J):
    n=len(V); print(f'{co} {vd} {T}C {k:15s} on, Mohm:',(.01/abs(d[:n])/1e6).round(1 if co!='ss' else 0),'| off, worst fA',(np.maximum(abs(d[n:2*n]),abs(d[2*n:]))*1e15).round(1),flush=True)
