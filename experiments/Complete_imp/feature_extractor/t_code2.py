"""current of the real bias reference for all 16 trim codes at a corner and at the supply the converter really delivers there (the detector team's table is for 0.9 V). usage: t_code2.py corner supply"""
from halver import *; from t_ref import lib2
co,v=sys.argv[1],float(sys.argv[2]); C=[f'{i:04b}' for i in range(16)]; L=[]      # pins b0 b1 b2 b3, 1 = leg on
for q in C: L+=[f"X{q} o{q} s{q} {' '.join('0' if c=='1' else 'v9' for c in q)} v9 0 iref9"]+[m(f'd{q}{i}',f'o{q}',f'o{q}' if i else f'o{q}','0','0',N,.42,20) for i in range(3)]
L=[l.replace(f' o{q} o{q} ',f' o{q} o{q} ') for l in L]
G=[f'Vr{j} r{j} 0 {x}' for j,x in enumerate(np.arange(.24,.36,.005))]; K=range(len(G)); G+=[m(f'c{j}{i}',f'r{j}',f'r{j}','0','0',N,.42,20) for j in K for i in range(3)]
d=run('code2'+co,f"* ref\n{lib2(co)}\n.option gmin=1e-16 reltol=1e-3 abstol=1e-14 vntol=1e-6 chgtol=1e-16 trtol=7 itl1=500 itl4=200 method=gear klu cshunt=1e-15\n.temp 37\n{conv.iref()}\nVs v9 0 pwl(0 0 10m {v})\n"+'\n'.join(L+G)+f"\n.tran 5m 5 0 20m uic\n.control\nset wr_singlescale\nrun\nwrdata @OUT@ {' '.join(f'v(o{q})' for q in C)} {' '.join(f'i(vr{j})' for j in K)}\nquit\n.endc\n.end\n",full=False,timeout=900)
x=np.arange(.24,.36,.005); lg=np.log(-d[-1,17:17+len(x)]*1e12); cur=lambda vb:float(np.exp(np.interp(vb,x,lg)))
print(co,v,{int(q[::-1],2):round(cur(d[-1,1+i]),1) for i,q in enumerate(C)},'| change in the last second, mV',round(float(abs(d[-1,1:17]-d[np.searchsorted(d[:,0],4),1:17]).max()*1e3),2))
