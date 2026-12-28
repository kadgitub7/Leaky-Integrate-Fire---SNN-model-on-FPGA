"""P-wave memory switch (fswb, 4/0.5) with the normal or the low-threshold NFET: current when off (memory slot against the read line) and resistance when on. usage: t_lvt.py"""
import os; os.environ.setdefault('TRIG','first')
from fx import *
import sp; from cells import NL
def one(co,v,tc,dev,a,y,on):
    d=run(f'lvt',f"* sw\n{sp.lib(co)}\n.option gmin=1e-18 abstol=1e-17 reltol=1e-5\n.temp {tc}\nVdd vdd 0 {v}\nVa a 0 {a}\nVy y 0 {y}\nVs s 0 {v if on else 0}\nVb sb 0 {0 if on else v}\n"+m('n','y','s','a','0',dev,4,.5)+'\n'+m('p','y','sb','a','vdd',P,4,.5)+"\n.control\nset wr_singlescale\nop\nwrdata @OUT@ i(va)\nquit\n.endc\n.end\n",timeout=60); return float(np.atleast_2d(d)[0,1])
if __name__=='__main__':
    for co,v,tc in (('tt',.879,37),('ss',.83,37),('ss',.83,20),('ff',.974,37),('ff',.974,45)):
        for nm_,dev in (('normal',N),('low threshold',NL)):
            off=[one(co,v,tc,dev,a,y,0)*1e15 for a,y in ((.3,.35),(.2,.45),(.15,.3))]; r=[.01/abs(one(co,v,tc,dev,a,a+.01,1))/1e3 for a in (.3,.4,.5)]; print(f'{co} {v} V {tc} C {nm_:14s} off, fA, slot/line .30/.35 .20/.45 .15/.30 V:',np.round(off,1),'| on, kohm at .3 .4 .5 V:',np.round(r,1),flush=True)
