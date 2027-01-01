"""power-on reset stages of both amplifiers on the real converter: converter and reference from 0 V, front end as a sink biased by vb, and at 0.5 s a ramp of 480 mV/s (as por) through the switching point of two Schmitt triggers of the amplifier. The larger bench (t_porbump.py) switched at 377 mV instead of the 487 mV of the static curve (t_smt.py) and is too mild.
usage: t_porconv.py corner load_nA [temp]"""
import sys; A=sys.argv[1:]; sys.argv=['x']; import corner; co,il=A[0],float(A[1]); te=float(A[2]) if len(A)>2 else 37; v9,code,legs,vin=corner.C0[co]; from halver import *; from mono import CAP,fixcap
s=open('spice/ecg_system_v12.spice').read(); s=fixcap(s[s.index('.subckt'):s.index('.subckt ecg_system')]); a0,T=.30,1.25
d=run(f'porconv_{co}_{te:g}',f"""* reset stages on the converter
{CAP}
{lib2(co)}
.option gmin=1e-16 reltol=3e-4 abstol=1e-14 vntol=1e-6 chgtol=1e-16 trtol=7 itl1=1000 itl4=200 method=gear klu cshunt=1e-15
.temp {te}
{s}
Vin vin 0 pwl(0 0 1m {vin})
X1 vin out vb vin halver
Xi vb su {' '.join('0' if q=='1' else 'out' for q in code)} out 0 iref9
Xd0 vb vb 0 0 sky130_fd_pr__nfet_01v8 w=0.42u l=20u
Xd1 vb vb 0 0 sky130_fd_pr__nfet_01v8 w=0.42u l=20u
Xd2 vb vb 0 0 sky130_fd_pr__nfet_01v8 w=0.42u l=20u
Cout out 0 20n
Vld out ol 0
{m('ld','ol','vb','0','0',N,.42,20,round(il*1e-9/31.7e-12))}
Va a 0 pwl(0 0 .45 0 .5 {a0} {T} {a0+.48*(T-.5):g})
Vs out os 0
Xs1 a y1 os 0 smt
Xs2 a y2 os 0 smt
Cy1 y1 0 5f
Cy2 y2 0 5f
.tran 20u {T} 0 100u uic
.control
set wr_singlescale
run
wrdata @OUT@ v(out) v(vb) v(a) v(y1) v(y2) i(vs) i(vld) i(vin)
quit
.endc
.end
""",full=False,timeout=3000); np.save(f'results/porconv_{co}_{te:g}.npy',d); t=d[:,0]; Q=np.r_[0,np.cumsum(np.diff(t)*(d[1:,6]+d[:-1,6])/2)]; J=np.r_[0,np.cumsum(-np.diff(t)*(d[1:,8]+d[:-1,8])/2)]*vin*1e9; w=t>.5; k=w&(d[:,4]<.2); j=np.argmax(k)
print(co,te,'C: ends at %.3f s'%t[-1],'| before %.1f mV'%(np.median(d[(t>.48)&(t<.5),1])*1e3),'| lowest %.1f mV at %.3f s'%(d[w,1].min()*1e3,t[w][d[w,1].argmin()]),'| stages switch at %.4f s, input %.0f mV'%(t[j],d[j,3]*1e3) if k.any() else 'NEVER','| end %.1f mV'%(d[-1,1]*1e3),'| vb lowest %.1f, end %.1f mV'%(d[w,2].min()*1e3,d[-1,2]*1e3),'| input energy 0.5 s to end %.1f nJ'%(np.interp(t[-1],t,J)-np.interp(.5,t,J)))
for x in np.arange(.5,t[-1]-.02,.025): q=(t>=x)&(t<x+.025); print('%.3f s  input %.0f  out %.1f..%.1f mV  vb %.1f  stages %.1f nA  load %.1f nA'%(x,np.interp(x,t,d[:,3])*1e3,d[q,1].min()*1e3,d[q,1].max()*1e3,np.median(d[q,2])*1e3,(np.interp(x+.025,t,Q)-np.interp(x,t,Q))/.025*1e9,np.median(d[q,7])*1e9))
