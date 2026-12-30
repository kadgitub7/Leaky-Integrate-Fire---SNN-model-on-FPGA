"""power converter complete and unforced: 1.8 V applied at t = 0, the halver starts itself, feeds the bias reference that sets its own clock, then takes the frontend load. usage: t_conv.py corner temp vin load_nA [T]"""
import sys; from halver import *
co,te,vi,il=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]); T=float(sys.argv[5]) if len(sys.argv)>5 else 1.2; CO=20; CODE=os.environ.get('CODE','0001')      # trim code of the reference: 0001 typical, 1001 slow, 0010 fast (corner.py)
d=run(f'conv{CODE}_{co}_{te:g}_{vi:g}_{il:g}',f"""* converter
{lib2(co)}
.option gmin=1e-16 reltol=1e-3 abstol=1e-13 vntol=1e-6 chgtol=1e-16 trtol=7 itl1=500 itl4=100 method=gear klu cshunt=1e-15
.temp {te}
{halver2()}
{conv.iref()}
Vin vin 0 pwl(0 0 5m {vi})
X1 vin out vb vin halver
Xi vb su {' '.join('0' if q=='1' else 'out' for q in CODE)} out 0 iref9
{DIO}
Cout out 0 {CO}n
Vld out ol 0
{m('ld','ol','vb','0','0',N,.42,20,round(il*1e-9/31.7e-12))}
Fq vq 0 Vin 1
Cq vq 0 1u
.ic v(vq)=0
.tran 20u {T} 0 40u uic
.control
set wr_singlescale
run
wrdata @OUT@ v(out) v(vb) v(x1.f1) v(x1.f2) v(vq) v(su) i(vld) v(x1.k2) i(vin)
quit
.endc
.end
""",timeout=4*3600,full=False)
t=d[:,0]; o,vb,f1,f2,q,su=d[:,1:7].T; w=t>t[-1]*.8; up=np.where((f1[1:]>.9)&(f1[:-1]<=.9)&w[1:])[0]
if len(up)<3: print('clock not running: out',o[-1].round(3),'vb',vb[-1].round(3)); raise SystemExit
a,b=up[0],up[-1]; D=t[b]-t[a]; iin=abs(q[b]-q[a])*1e-6/D; av=np.trapezoid(o[a:b],t[a:b])/D; iL=np.trapezoid(d[a:b,7],t[a:b])/D; pl=np.trapezoid(d[a:b,7]*o[a:b],t[a:b])/D; dE=.5*CO*1e-9*(o[b]**2-o[a]**2)/D
print(f'{co} {te:g} C {vi:g} V, load (mirrored from vb) {iL*1e9:.2f} nA: end {t[-1]:.2f} s | output {av*1e3:.0f} mV, ripple {np.ptp(o[a:b])*1e3:.1f} mV with {CO} nF | clock {(len(up)-1)/D:.0f} Hz | input {iin*1e9:.2f} nA = {iin*vi*1e9:.2f} nW, load {pl*1e9:.2f} nW, efficiency {pl/(iin*vi+0)*100:.1f} % (stored-energy change {dE*1e9:+.2f} nW) | reference inside the load path on top | vb {vb[a:b].mean()*1e3:.0f} mV | output reaches 0.8 V at {t[np.argmax(o>.8)]:.2f} s',flush=True)
