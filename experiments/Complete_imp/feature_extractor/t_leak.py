"""off-state and on-state currents of the switch candidates (source at Vs, drain 0.3 V higher)"""
from fx import *; PH='sky130_fd_pr__pfet_01v8_hvt'
S=[(N,.42,.5),(N,.42,1),(N,.42,4),(N,1,.5),(P,.42,.5),(P,1,.5),(PH,.42,.5)]
def one(a):
    co,T=a; n=f"* l\n{lib(co)}\n.option gmin=1e-20 abstol=1e-20 reltol=1e-5\n.temp {T}\nVdd vdd 0 .9\nVg g 0 0\nVs s 0 0\n"
    for i,(d,w,l) in enumerate(S): b,q=('0','g') if d==N else ('vdd','gp'); n+=f"Ed{i} x{i} 0 vol='v(s)+.3'\nVm{i} x{i} d{i} 0\n"+m(f'{i}',f'd{i}',q,'s',b,d,w,l)+'\n'
    n+="Eg gp 0 vol='.9-v(g)'\n.control\n"+''.join(f"alter Vs {v}\ndc Vg 0 .9 .9\n" for v in (0,.1,.3,.5))+"set wr_singlescale\n"+"set appendwrite\n"+''.join(f"setplot dc{k+1}\nwrdata @OUT@ {' '.join(f'i(vm{i})' for i in range(len(S)))}\n" for k in range(4))+"quit\n.endc\n.end\n"
    d=run(f'lk{co}{T}',n); return co,T,d
for co,T,d in map(one,(('tt',37),('ff',37),('ff',50))):
    print(co,T); 
    for i,(dv,w,l) in enumerate(S): print('  ',dv[15:],w,l,'off fA at Vs 0/.1/.3/.5:',(d[::2,i+1]*1e15).round(2),'on nA',(d[1::2,i+1]*1e9).round(3))
