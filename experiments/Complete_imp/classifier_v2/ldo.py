"""0.9 V regulator for the frontend from the 1.8 V supply. SKY130 devices only, nA bias, no .ic, one 1 uF ceramic capacitor on the output (off chip).
2T reference (~0.18 V) = 1/5 of the output through five equal PFET diodes; five-transistor error amplifier; PFET pass device; constant-gm bias with start-up."""
import sys; from t_ref import *; from cells import m,r,c,N,NL
def ldo():
    L=[f'Xna{k} vin 0 vref 0 {NV} w=1u l=8u' for k in range(16)]+[f'Xnb{k} vref vref 0 0 {NH} w=7u l=4u' for k in range(8)]+[c('ref','vref','0',2000)]
    L+=[f'Xsu vin 0 nb 0 {NV} w=1u l=8u',m('B1','nb','nb','0','0',N,2,8),m('B2','pb','nb','s','0',N,16,8)]+[r(f'B{k}',a,b,1e7) for k,(a,b) in enumerate((('s','s1'),('s1','s2'),('s2','s3'),('s3','s4'),('s4','s5'),('s5','0')))]+[m('B3','nb','pb','vin','vin',P,2,8),m('B4','pb','pb','vin','vin',P,2,8)]   # native Xsu feeds nb until it has risen, then turns itself off
    L+=[m('T','t','pb','vin','vin',P,2,8),m('A','x','fb','t','t',P,20,2),m('B','y','vref','t','t',P,20,2),m('C','x','x','0','0',N,2,8),m('D','g','x','0','0',N,2,8),m('E','y','y','0','0',N,2,8),m('F','q','y','0','0',N,2,8),m('G','q','q','vin','vin',P,2,8),m('H','g','q','vin','vin',P,2,8),m('P','out','g','vin','vin',P,30,.35),m('W1','w','q','vin','vin',P,2,8),m('W2','w','x','0','0',N,3,8),m('W3','out','w','0','0',N,2,2)]   # W1-W3: overvoltage clamp, conducts only when fb is ~10 mV above vref
    s=['out','a4','a3','a2','fb','0']; L+=[m(f'V{k}',s[k+1],s[k+1],s[k],s[k],PL,8,4) for k in range(5)]
    return '\n'.join(['.subckt ldo vin out']+L+['.ends ldo'])
def one(a):
    co,t,v=a
    d=run(f'ldo{co}{t}{v}'.replace('.','_'),f"""* ldo
{lib2(co)}
.option gmin=1e-16 reltol=1e-4 abstol=1e-15 itl1=500 itl4=100 method=gear
.temp {t}
{ldo()}
Vin vin 0 pwl(0 0 10m {v})
X1 vin out ldo
Cout out x 1u
Resr x 0 20m
Il out 0 pwl(0 0 1 0 1.000001 50n 2 50n 2.000001 10u 2.05 10u 2.050001 50n)
.tran 1m 3 0 5m uic
.control
run
wrdata @OUT@ v(out) i(vin) v(x1.vref) v(x1.fb) v(x1.pb) v(x1.nb) v(x1.g) v(x1.x) v(x1.y) v(x1.q) v(x1.t) v(x1.s)
quit
.endc
.end
""",full=True,timeout=900); T=d[:,0]; at=lambda q,k:float(np.interp(q,T,d[:,2*k+1])); o=d[:,1]; ok=np.where(abs(o-at(.99,0))>.01)[0]; ok=ok[ok<np.searchsorted(T,.99)]; ok=T[ok[-1]] if len(ok) else 0
    w=lambda a,b:o[(T>a)&(T<b)]
    return f'{co} {t}C {v}V: out {at(.99,0)*1e3:.1f} mV (no load) {at(1.99,0)*1e3:.1f} (50 nA) {at(2.049,0)*1e3:.1f} (10 uA) | vref {at(.99,2)*1e3:.1f} fb {at(.99,3)*1e3:.1f} | own current {-at(.99,1)*1e9:.2f} nA | start-up {ok*1e3:.0f} ms | burst dip {(at(1.99,0)-w(2,2.05).min())*1e3:.1f} overshoot {(w(2.05,3).max()-at(1.99,0))*1e3:.1f} mV, ripple {np.ptp(w(1.8,1.99))*1e3:.2f} mV'
if __name__=='__main__':
    def g(j):
        try: return one(j)
        except Exception as e: return str(j)+' ERR '+str(e)[-500:]
    J=[('tt',27,1.8),('tt',0,1.8),('tt',50,1.8),('ss',0,1.62),('ff',50,1.98),('sf',27,1.62),('fs',27,1.98),('ss',50,1.8),('ff',0,1.8)]
    for x in ThreadPoolExecutor(3).map(g,J[:int(sys.argv[1])] if len(sys.argv)>1 else J): print(x,flush=True)
