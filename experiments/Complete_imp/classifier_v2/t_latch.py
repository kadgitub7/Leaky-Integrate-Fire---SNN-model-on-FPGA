"""output latch: leakage in both states, and that it captures and holds"""
from sp import *; from chip import *; from concurrent.futures import ThreadPoolExecutor
def one(a):
    c,t,v=a; tag=f'la{c}{t}'; d=run(tag,f'* l\n{lib(c)}\n{OPT}\n.temp {t}\n{latch()}\nV1 a 0 {v}\nV2 b 0 {v}\nVd d1 0 pwl(0 {v} 1u {v} 1.01u 0)\nVe d2 0 pwl(0 0 1u 0 1.01u {v})\nVs stb 0 pwl(0 0 .5u 0 .51u {v} .57u {v} .58u 0)\nX1 d1 stb q1 a latch\nX2 d2 stb q2 b latch\nC1 q1 0 20f\nC2 q2 0 20f\n.tran 1n 40u uic\n.control\nrun\nwrdata @OUT@ i(v1) i(v2) v(q1) v(q2)\nquit\n.endc\n.end\n')
    f=lambda k:d[d[:,0]>30e-6][:,2*k+1].mean(); return f'{c} {t}C {v}V: stored 1 {-f(0)*1e9:.3f} nA, stored 0 {-f(1)*1e9:.3f} nA, outputs {f(2):.2f} {f(3):.2f}'
if __name__=='__main__':
    for x in ThreadPoolExecutor(2).map(one,[('tt',27,1.8),('ff',50,1.98),('ss',0,1.62)]): print(x)
