from sp import *; from cells import *; import sys
from concurrent.futures import ThreadPoolExecutor
HEAD=lambda c,t:f'* t\n{lib(c)}\n{OPT}\n.temp {t}\nVdd vdd 0 1.8\nVcm vcm 0 .3\nIpb pb 0 1u\nXpbd pb pb vdd vdd {P} w=2u l=1u\n'
def drv(a):
    c,t,kw=a; tag=f'd{c}{t}{abs(hash(str(kw)))%9999}'
    # unity buffer loaded by 150 uA either way at the rows' extreme voltages
    d=run(tag,HEAD(c,t)+driver(**kw)+'\nX1 out in out pb vdd rowdrv\nVin in 0 .3\nBl out 0 I=(v(in)-.3)*1e-3\nVm vdd2 0 1.8\n.control\ndc Vin .15 .45 .05\nwrdata @OUT@ v(out) i(vdd)\nquit\n.endc\n.end\n')
    e=(d[:,1]-d[:,0])*1e3; iq=-d[3,3]*1e6-3
    s=run(tag+'t',HEAD(c,t)+driver(**kw)+'\nX1 out in out pb vdd rowdrv\nVin in 0 pwl(0 .15 1u .15 1.01u .45 3u .45 3.01u .15)\nRl out vcm 2k\nCl out 0 1p\n.tran 2n 5u\n.control\nrun\nwrdata @OUT@ v(out)\nquit\n.endc\n.end\n')
    T=s[:,0]*1e6; v=s[:,1]; st=[]
    for t0,t1 in ((1.01,3),(3.01,5)):
        k=(T>t0)&(T<t1); f=v[k][-1]; b=np.where(abs(v[k]-f)>1e-3)[0]; st.append(T[k][b[-1]]-t0 if len(b) else 0)
    return f'driver {c}{t:>4} {kw}: error mV {np.round(e,2)} Iq {iq:.0f} uA, settle 1mV up {st[0]:.2f} down {st[1]:.2f} us, peak {(v.max()-.45)*1e3:.0f} mV'
def neu(a):
    c,t,kw=a; tag=f'n{c}{t}{abs(hash(str(kw)))%9999}'
    # column: 160 uS source to a row voltage; output loaded by 50 uS to vcm
    d=run(tag,HEAD(c,t)+neuron(**kw)+'\nX1 col vcm out pb vdd neuron\nVr row vcm 0\nRc row col 6.2k\nRl out vcm 20k\n.control\ndc Vr -.06 .03 .01\nwrdata @OUT@ v(out) v(col) i(vdd)\nquit\n.endc\n.end\n')
    s=run(tag+'t',HEAD(c,t)+neuron(**kw)+'\nX1 col vcm out pb vdd neuron\nVr row vcm pwl(0 .03 1u .03 1.01u -.045 3u -.045 3.01u -.005)\nRc row col 6.2k\nCc col 0 200f\nCl out 0 150f\nRl out vcm 20k\n.tran 2n 5u\n.control\nrun\nwrdata @OUT@ v(out)\nquit\n.endc\n.end\n')
    T=s[:,0]*1e6; v=s[:,1]; st=[]
    for t0,t1 in ((1.01,3),(3.01,5)):
        k=(T>t0)&(T<t1); f=v[k][-1]; b=np.where(abs(v[k]-f)>1e-3)[0]; st.append(T[k][b[-1]]-t0 if len(b) else 0)
    return f'neuron {c}{t:>4} {kw}: out-vcm mV {np.round((d[:,1]-.3)*1e3,1)} | col mV {np.round((d[:,3]-.3)*1e3,1)} Iq {-d[-1,5]*1e6-1:.1f} uA, settle {st[0]:.2f} {st[1]:.2f} us, peak {(v.max()-v[(T>2.8)&(T<3)][-1])*1e3:.0f} mV'
if __name__=='__main__':
    J=[(q,(c,t,{})) for q in (neu,drv) for c,t in (('tt',27),('ss',0),('ff',50))]
    def g(j):
        try: return j[0](j[1])
        except Exception as e: return repr(j[1])+' ERR '+str(e)[-700:]
    for x in ThreadPoolExecutor(3).map(g,J): print(x,flush=True)
