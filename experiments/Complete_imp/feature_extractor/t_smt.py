"""Schmitt trigger of the amplifier's power-on reset: slow ramp at the input (480 mV/s as por), current and switching point, ideal supply. usage: t_smt.py"""
import sys; sys.argv=['x']; import corner; from halver import *; from mono import CAP,fixcap
from concurrent.futures import ThreadPoolExecutor as P_
s=open('spice/ecg_system_v12.spice').read(); s=s[s.index('.subckt smt'):]; s=s[:s.index('.ends')+5]
def one(a):
    co,rt=a; v,_,_,_=corner.C0[co]; d=run(f'smt_{co}_{rt}',f"* smt\n{lib2(co)}\n.option gmin=1e-16 reltol={rt} abstol=1e-15 vntol=1e-7 chgtol=1e-17 trtol=7 itl1=500 itl4=100 method=gear klu\n.temp 37\n{s}\nV1 vdd 0 {v}\nVa a 0 pwl(0 .1 1 .7)\nX1 a y vdd 0 smt\nCy y 0 5f\n.tran 200u 1 0 200u\n.control\nset wr_singlescale\nrun\nwrdata @OUT@ v(a) v(y) i(v1)\nquit\n.endc\n.end\n",full=False,timeout=300); return co,rt,v,d
with P_(3) as p:
    for co,rt,v,d in p.map(one,[(c,r) for c in ('ss','tt','ff') for r in ('1e-3','1e-5')]):
        j=np.argmax(d[:,2]<v/2); print(co,rt,'supply %.3f: switches at %.0f mV'%(v,d[j,1]*1e3),'| current nA at input mV',{int(x):round(float(np.interp(x*1e-3,d[:,1],-d[:,3]))*1e9,2) for x in (300,350,377,400,450,500,550)},'peak %.1f'%(-d[:,3].min()*1e9))
