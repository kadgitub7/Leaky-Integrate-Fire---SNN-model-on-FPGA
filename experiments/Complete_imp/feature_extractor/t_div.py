"""start-up divider alone: tap voltage before (vb = 0) and after (vb = running value) the reference is up"""
from fx import *; from cells import m,P,N
for w,l,k,q in ((.42,4,4,4),(.42,2,4,4)):
    o=[]
    for co,te,vi,vb in (('tt',37,1.8,.3),('ss',20,1.62,.33),('ff',45,1.98,.25),('ss',45,1.62,.31)):
        s=['vin','k1','k2','k3','k4','0']; K='\n'.join([m(f'K{i}',s[i+1],s[i+1],s[i],s[i],P,w,l,q) for i in range(5)]+[m('K10','k2','vb','0','0',N,.42,20,k)])
        d=run(f'div_{co}',f'* d\n{lib2(co)}\n.option gmin=1e-17 abstol=1e-15 reltol=1e-3 itl1=1000 itl2=500\n.temp {te}\nVin vin 0 {vi}\nVb vb 0 pwl(0 0 1 0 1.1 {vb})\n{K}\n.ic v(k1)={vi*.8} v(k2)={vi*.6} v(k3)={vi*.4} v(k4)={vi*.2}\n.tran 5m 2 0 5m uic\n.control\nset wr_singlescale\nrun\nwrdata @OUT@ v(k2) i(vin)\nquit\n.endc\n.end\n',full=False)
        o.append(f'{co}{te}: tap {np.interp(.99,d[:,0],d[:,1]):.3f}->{d[-1,1]:.3f} V, {-np.interp(.99,d[:,0],d[:,2])*1e12:.1f}->{-d[-1,2]*1e12:.0f} pA')
    print(w,l,k,' | '.join(o),flush=True)
