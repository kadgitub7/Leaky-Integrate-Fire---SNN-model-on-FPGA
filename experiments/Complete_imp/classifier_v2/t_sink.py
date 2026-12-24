"""layer-2 output stage at high class current: current reaching the decision circuit's input mirror against the current wanted (0-180 uA). usage: t_sink.py"""
import sys; from sp import *; from chip import *; from concurrent.futures import ThreadPoolExecutor
G=6e-4   # typical summed conductance of a class column
def one(a):
    co,t,v,w,l=a; I=np.arange(10,181,10.)
    pts=' '.join(f'{1+k*.4+.05:.2f}u {VC+I[k]*1e-6/G:.5f} {1+k*.4+.4:.2f}u {VC+I[k]*1e-6/G:.5f}' for k in range(len(I)))
    d=run(f'snk{co}{int(t)}{w}{l}'.replace('.','_'),f'* s\n{lib(co)}\n{OPT} cshunt=1e-15\n.temp {t}\n{subckts()}\nVdd vdd 0 pwl(0 0 .1u {v})\nVcm vcm 0 {VC}\nXb pb nb vdd biasgen\nVe s 0 pwl(0 {VC} 1u {VC} {pts})\nRe s e {1/G}\nCe e 0 300f\nXs e vcm i pb vdd sink\nVm i2 i 0\n{m("D","i2","i2","vdd","vdd",P,w,l)}\n.tran 5n {1+.4*len(I)}u 0 20n uic\n.control\nrun\nwrdata @OUT@ i(vm) v(e) v(i)\nquit\n.endc\n.end\n')
    T=d[:,0]*1e6; q=lambda k:np.interp(1+.4*np.arange(len(I))+.38,T,d[:,2*k+1]); return f'{co} {t}C {v}V input mirror {w}/{l}: got uA {np.round(abs(q(0))*1e6,0).astype(int)} | mirror node V {np.round(q(2)[[5,9,13,17]],2)} at 60/100/140/180'
if __name__=='__main__':
    print('wanted',np.arange(10,181,10))
    for x in ThreadPoolExecutor(2).map(one,[(c,t,v,w,l) for w,l in ((40,1),(80,.5),(120,.5)) for c,t,v in (('ss',0,1.62),('tt',27,1.8))]): print(x,flush=True)
