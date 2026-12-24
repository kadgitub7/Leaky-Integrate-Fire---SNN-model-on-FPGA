"""rectified input channel (F4): row voltages against |feature - centre|, over corners; slow sweep in time (static curve), then two fast steps"""
from sp import *; from chip import *; from concurrent.futures import ThreadPoolExecutor
def one(a):
    co,t,v=a; i=RECT[0]
    d=run(f'rect{co}{t}',f'* r\n{lib(co)}\n{OPT.replace("gear","trap") if co=="ff" else OPT} cshunt=1e-15\n.temp {t}\n{subckts()}\nVdd vdd 0 pwl(0 0 1u {v})\nVcm vcm 0 pwl(0 0 1u {VC})\nIpb pb 0 pwl(0 0 1u 1.2u)\nXpbd pb pb vdd vdd {P} w=2u l=1u\nVf f{i} 0 pwl(0 .27 5u .27 25u .55 26u .55 26.01u .3 28u .3 28.01u .43 30u .43)\n'+'\n'.join(channel(i))+f'\nRlp rp{i} vcm 1k\nRln rn{i} vcm 1k\n.tran 10n 30u 0 50n uic\n.control\nrun\nwrdata @OUT@ v(f{i}) v(rn{i}) v(rp{i}) v(a{i}) v(u{i}) i(vdd)\nquit\n.endc\n.end\n')
    T=d[:,0]*1e6; q=d[:,1::2]; f=np.linspace(.27,.55,15); s=(T>5)&(T<25); g=lambda k:np.interp(f,q[s,0],q[s,k]); want=VC+.15-2*GAIN[i]*abs(f-CEN[i]); st=[]
    for a_,b_ in ((26.01,28),(28.01,30)): k=(T>a_)&(T<b_); y=q[k,1]; w=np.where(abs(y-y[-1])>1e-3)[0]; st.append(T[k][w[-1]]-a_ if len(w) else 0)
    return f'{co} {t}C: rn error mV {np.round((g(1)-want)*1e3,1)} | rp error {np.round((g(2)-2*VC+want)*1e3,1)} | supply {-g(5)[7]*1e6:.0f} uA | settle 1 mV {st[0]:.2f} {st[1]:.2f} us'
if __name__=='__main__':
    for x in ThreadPoolExecutor(2).map(one,[('tt',27,1.8),('ss',0,1.62),('ff',50,1.98)]): print(x,flush=True)
