"""power sequencer: pulse widths over corners, second beat, state after supply ramp, idle leakage"""
import sys; from sp import *; from chip import *; from concurrent.futures import ThreadPoolExecutor
def one(a):
    c,t,v=a; tag=f'sq{c}{int(t)}'; d=run(tag,f'* q\n{lib(c)}\n{OPT}\n.temp {t}\n{seq()}\nV1 vdda 0 pwl(0 0 1u {v})\nVg go 0 pwl(0 0 10u 0 10.05u .87 30u .87 30.05u 0 40u 0 40.05u .87 41u .87 41.05u 0)\nV9 vdd09 0 pwl(0 0 2u .87)\nX1 go en stb vdd09 vdda seq\nCe en 0 100f\nCs stb 0 60f\n.tran 20n 55u 0 100n uic\n.control\nrun\nwrdata @OUT@ v(en) v(stb) i(v1) i(v9)\nquit\n.endc\n.end\n')
    T=d[:,0]*1e6; en,sb,i=d[:,1],d[:,3],-d[:,5]-d[:,7]; X=lambda s,a,b:[(T[k]) for k in range(1,len(T)) if a<T[k]<b and (s[k]>v/2)!=(s[k-1]>v/2)]
    o=[]
    for t0 in (10,40): e,q=X(en,t0-1,t0+12),X(sb,t0-1,t0+12); o.append(f'en +{e[0]-t0:.2f}..{e[-1]-t0:.2f} ({len(e)//2} pulse) store {q[0]-e[0]:.2f}..{q[-1]-e[0]:.2f} ({len(q)//2})')
    w=(T>9.95)&(T<15); w2=(T>8)&(T<9.9); return f'{c} {t}C {v}V: '+' | '.join(o)+f' us | energy {np.trapezoid(i[w],T[w])*v*1e6:.1f} pJ, idle {i[w2].mean()*1e9:.2f} nA (go low), {i[(T>25)&(T<29)].mean()*1e9:.2f} nA (go high), en at 9 us {np.interp(9,T,en):.2f}'
if __name__=='__main__':
    def g(j):
        try: return one(j)
        except Exception as e: return str(j)+' ERR '+str(e)[-500:]
    for x in ThreadPoolExecutor(3).map(g,[('tt',27,1.8),('ss',0,1.62),('ff',50,1.98),('sf',27,1.62),('fs',27,1.98)] if len(sys.argv)<2 else [('sf',27,1.8),('fs',27,1.8)]): print(x,flush=True)
