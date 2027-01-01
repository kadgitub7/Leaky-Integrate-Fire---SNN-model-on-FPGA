"""power-on reset of the two amplifiers: por rises slowly through the switching point of its Schmitt trigger, which then conducts once per power-up (front end alone, ideal supply: 17 nA per amplifier typical, 212 nA fast). Does the real converter survive it? Converter, reference and both amplifiers from 0 V, inputs at rest, the other blocks as a current sink biased by vb.
usage: t_porbump.py corner load_nA [T]   (corner conditions from corner.py)"""
import sys; A=sys.argv[1:]; sys.argv=['x']; import corner; co,il=A[0],float(A[1]); T=float(A[2]) if len(A)>2 else 1.6; v9,code,legs,vin=corner.C0[co]; import re; from halver import *
from mono import CAP,fixcap
s=open('spice/ecg_system_v12.spice').read(); s=fixcap(s[s.index('.subckt'):s.index('.subckt ecg_system')])
d=run(f'porbump_{co}',f"""* power-on reset
{CAP}
{lib2(co)}
.option gmin=1e-16 reltol=1e-3 abstol=1e-13 vntol=1e-6 chgtol=1e-16 trtol=7 itl1=500 itl4=100 method=gear klu cshunt=1e-15
.temp 37
{s}
Vin vin 0 pwl(0 0 1m {vin})
X1 vin out vb vin halver
Xi vb su {' '.join('0' if q=='1' else 'out' for q in code)} out 0 iref9
Xfe1 a1 a1 e1 por1 rs1 vb va 0 fe9
Xfe2 a1 a1 e2 por2 rs2 vb va 0 fe2
Vamp out va 0
Va a1 0 .3
Xd0 vb vb 0 0 sky130_fd_pr__nfet_01v8 w=0.42u l=20u
Xd1 vb vb 0 0 sky130_fd_pr__nfet_01v8 w=0.42u l=20u
Xd2 vb vb 0 0 sky130_fd_pr__nfet_01v8 w=0.42u l=20u
Cout out 0 20n
Vld out ol 0
{m('ld','ol','vb','0','0',N,.42,20,round(il*1e-9/31.7e-12))}
.tran 20u {T} 0 100u uic
.control
set wr_singlescale
run
wrdata @OUT@ v(out) v(vb) v(por1) v(por2) v(rs1) v(rs2) i(vamp) i(vld) i(vin) v(e1) v(e2)
quit
.endc
.end
""",full=False,timeout=3000); np.save(f'results/porbump_{co}.npy',d); t=d[:,0]; Q=np.r_[0,np.cumsum(np.diff(t)*(d[1:,7]+d[:-1,7])/2)]; print(co,len(t),'points to %.3f s'%t[-1])
for x in np.arange(.1,t[-1]-.02,.05): w=(t>=x)&(t<x+.05); print('%.2f s  out %.1f..%.1f mV  vb %.1f  por %.0f %.0f  rs %.2f %.2f  amps %.1f nA  load %.1f nA'%(x,d[w,1].min()*1e3,d[w,1].max()*1e3,np.median(d[w,2])*1e3,np.median(d[w,3])*1e3,np.median(d[w,4])*1e3,np.median(d[w,5]),np.median(d[w,6]),(np.interp(x+.05,t,Q)-np.interp(x,t,Q))/.05*1e9,np.median(d[w,8])*1e9))
