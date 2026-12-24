"""bias start-up, layer-2 sink and winner-take-all, per corner"""
from sp import *; from chip import *; from concurrent.futures import ThreadPoolExecutor
def one(a):
    co,t,v=a; tag=f'bl{co}{t}{v}'.replace('.','_'); I=np.array([60,57,40,20,10.])
    d=run(tag,f'* b\n{lib(co)}\n{OPT}\n.temp {t}\n{subckts()}\nVdda vdda 0 {v}\nVen en 0 pwl(0 0 .5u 0 .51u {v})\nVref vref 0 .3\n{m("PG","vdd","enb","vdda","vdda",PH,50,.15,20)}\n{m("EP","enb","en","vdda","vdda",P,8,.15)}\n{m("EN","enb","en","0","0",N,4,.15)}\nXbias pb nb vdd biasgen\nXvcm vref vcm pb vdd vcmbuf\n{c('vcm','vcm','0',4000)}\nXmon mon nb 0 0 {N} w=4u l=2u\nVmon mon 0 .6\n'
      +'\n'.join(f'Ve{k} s{k} 0 pwl(0 0 .6u 0 .7u {.3+I[k]*1.5e-3} 4u {.3+I[k]*1.5e-3} 4.1u {.3+I[[1,0,2,3,4][k]]*1.5e-3})\nRe{k} s{k} e{k} 1.5k\nCe{k} e{k} 0 300f\nXs{k} e{k} vcm i{k} pb vdd sink' for k in range(5))
      +'\nXwta '+' '.join(f'i{k}' for k in range(5))+' '+' '.join(f'o{k}' for k in range(5))+' pb nb vdd wta\n.tran 5n 7u uic\n.control\nrun\nwrdata @OUT@ i(vmon) v(e0) v(i0) v(o0) v(o1) v(xwta.n0) v(xwta.n1) i(vdda) v(vcm) v(pb)\nquit\n.endc\n.end\n')
    T=d[:,0]*1e6; g=lambda t,k:float(np.interp(t,T,d[:,2*k+1])); I_=-d[:,1]*1e6; fin=np.interp(3.9,T,I_); b=np.where(abs(I_[T<3.9]/fin-1)>.05)[0][-1]
    f=lambda t0,k,lev:next((x-t0 for x,y in zip(T,d[:,2*k+1]) if x>t0 and (y>.9 if lev else y<.9)),9)
    k=(T>3)&(T<3.95); rip=np.ptp(d[k,3])*1e3
    return f'{co} {t}C {v}V: Iref {fin:.2f} uA (5% after {T[b]-.5:.2f} us) vcm {g(3.9,8)*1e3:.1f} col {g(3.9,1)*1e3:.1f} mV (ripple {rip:.2f}) mirror node {g(3.9,2):.2f} | A wins: o0 {g(3.9,3):.2f} o1 {g(3.9,4):.2f}, after swap o0 {g(6.9,3):.2f} o1 {g(6.9,4):.2f}, swap time {f(4.05,4,1):.2f} us | supply {-g(3.9,7)*1e6:.0f} uA, off {-g(.45,7)*1e9:.1f} nA'
if __name__=='__main__':
    def g(j):
        try: return one(j)
        except Exception as e: return str(j)+' ERR '+str(e)[-900:]
    for x in ThreadPoolExecutor(3).map(g,[('tt',27,1.8),('ss',0,1.62),('ff',50,1.98),('sf',27,1.62),('fs',27,1.62),('ss',50,1.62)]): print(x,flush=True)
