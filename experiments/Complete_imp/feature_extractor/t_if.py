"""what the classifier's wake-up does to the floating feature nodes (4-column classifier, real hold capacitors). usage: t_if.py wd(ratio) wv wvd [cap factor] [corner]"""
from clsys import *; import clsys
A=[float(q) for q in sys.argv[1:4]]; KF=1; CO=sys.argv[4] if len(sys.argv)>4 else 'tt'; VB=.30
g=tf.weights(); g=(g[0][:,:4],g[1][:,:4],np.r_[g[2][:4],g[2][-1:]]); sub,body=build(g,C0,H0,*A)
# real hold network: top capacitor, wide switch, hold capacitor (F3's bottom plate sits on the F8 hold capacitor)
CAPS=[('f0','z_b1',2),('z_rr','0',8),('f1','z_b3',1),('z_g1','0',6),('f2','z_rr',1),('f3','z_b5',2),('z_sl','0',4),('z_la','0',.05),('f4','0',2),('f5','z_b2',1),('f6','z_h7',1),('z_h7','0',2),('f7','0',6),('vref','0',50)]
SWN='\n'.join(sum([[m(f'q{i}n',b_,'vdd09',a_,'0',N,.42 if i in (1,4) else 4,.5),m(f'q{i}p',b_,'0',a_,'vdd09',PF,.42 if i in (1,4) else 4,.5)] for i,(a_,b_) in enumerate((('z_b1','z_rr'),('z_b3','z_g1'),('z_b5','z_la'),('z_la','z_sl'),('z_b2','f7')))],[])+[m('qe1','z_b3','en','z_g1','0',N,.42,.5),m('qe4','z_b2','en','f7','0',N,.42,.5)])
from cells import c as cap_
def one(u):
    F=VB+C0+u*H0; q=['v(vref)']+[f'v(f{i})' for i in range(8)]+[f'v(rn{i})' for i in range(8)]+[f'v(b{i})' for i in range(8)]+['v(en)','v(stb)','v(vcm)']; n0=[f'f{i}' for i in range(8)]+['vref']+['z_b1','z_rr','z_b3','z_g1','z_b5','z_la','z_sl','z_h7','z_b2']; v0=list(F)+[VB]+[.09,.09]+[VB]*6+[F[7]]
    hold='\n'.join(f"Bz{k} {a} 0 I='1e-4*(v({a})-{b:.6f})*(time<9.5e-6 ? 1 : 0)'" for k,(a,b) in enumerate(zip(n0,v0)))
    d=run(f'if{"_".join(sys.argv[1:])}_{u*100:.0f}',f'* if\n{lib(CO)}\n{tf.OPT} cshunt=1e-15\n.temp 37\n{sub}\n{body}\nXseq go en stb vdd09 vdda seq\nVdda vdda 0 pwl(0 0 1u 1.8)\nV9 vdd09 0 pwl(0 0 1u .9)\nVg go 0 pwl(0 0 10u 0 10.05u .9)\n'+'\n'.join(cap_(f'cc{k}',a,b,x*1000) for k,(a,b,x) in enumerate(CAPS))+f'\n{SWN}\n{hold}\n.save {" ".join(q)}\n.tran 10n 14u 0 50n uic\n.control\nrun\nwrdata @OUT@ {" ".join(q)}\nquit\n.endc\n.end\n',timeout=1000)
    t=d[:,0]*1e6; D=d[:,1::2]; ts=t[(D[:,-2]>.9)&(t>10)][0]; a=lambda T:np.array([np.interp(T,t,D[:,k]) for k in range(D.shape[1])]); return a(9.4),a(ts),a(ts-.5),ts
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    U=(-.9,0.,.9); R=list(ThreadPoolExecutor(3).map(one,U)); M=np.array([(b-a)[1:9]-(b-a)[0] for a,b,_,_ in R])*1e3
    print(sys.argv[1:],'vref moved mV',[f'{(b[0]-a[0])*1e3:.2f}' for a,b,_,_ in R],'vcm',R[1][1][-1].round(4),'store at us',round(R[1][3],2)); print('  feature - vref shift at centre, mV',M[1].round(1),'\n  slope error %',((M[2]-M[0])/(1.8*H0*1e3)*100).round(1),'\n  bend at the ends, mV',((M[0]+M[2])/2-M[1]).round(1)); print('  row error (rn - ideal) mV',*[(b[9:17]-(b[-1]-.15*u*np.ones(8))).round(4)*1e3 for u,(a,b,_,_) in zip(U,R)],'still moving',max(abs((b-e)[1:9]).max() for _,b,e,_ in R)*1e3)
