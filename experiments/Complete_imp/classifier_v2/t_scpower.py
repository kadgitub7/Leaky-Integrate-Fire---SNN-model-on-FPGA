"""power stage of the converter (sc.py) with an outside clock, so that tight solver tolerances are affordable. Output held at a set voltage; charge meters; checks that charge is conserved (output = 2 x switch input). usage: t_scpower.py [job ...]"""
from sc import *
def one(a):
    co,t,v,f,vo=a; h=[x for x in halver().split('\n')]
    keep=[x for x in h if not re.match(r'X[PNT]?(P|N|T)?[1-7]\d? ',x) and not x.startswith('XR')]; keep=[x.replace('vin out vb vc','vin out ck vc') for x in keep]
    T=4.2/f; n=f'scp{co}{int(t)}{v}{vo}'.replace('.','_')
    d=run(n,f"""* power stage
{lib2(co)}
.option gmin=1e-15 reltol=1e-3 abstol=1e-13 vntol=1e-6 itl1=500 itl4=100 method=gear klu cshunt=1e-15
.temp {t}
{chr(10).join(keep)}
Vin vin 0 {v}
Vc vc 0 {v}
Vck ck 0 pulse(0 {v} {.25/f} 200n 200n {.5/f} {1/f})
X1 vin out ck vc halver
Vo out 0 {vo}
Fq1 0 q1 Vo 1
Fq2 q2 0 Vin 1
Fq3 q3 0 Vc 1
Cq1 q1 0 100p
Cq2 q2 0 100p
Cq3 q3 0 100p
.ic v(q1)=0 v(q2)=0 v(q3)=0 v(x1.top)={vo} v(x1.bot)=0
.tran 1u {T} 0 {.01/f} uic
.control
set num_threads=1
run
wrdata @OUT@ v(q1) v(q2) v(q3) v(x1.f1) v(x1.f2) v(x1.top) v(x1.bot)
quit
.endc
.end
""",timeout=600); t_=d[:,0]; q=d[:,1::2]; I=lambda k:(np.interp(4/f,t_,q[:,k])-np.interp(2/f,t_,q[:,k]))*100e-12*f/2; io,ip,ic=I(0),I(1),I(2); both=((q[:,3]>.3)&(q[:,4]>.3)).mean()
    return f'{co} {t}C {v}V {f} Hz, out held at {vo} V: delivers {io*1e9:.3f} nA, switches take {ip*1e9:.3f} nA (charge balance: {(2*ip-io)/f*1e12:.2f} pC per cycle lost, stray capacitor alone {2e-12*vo*1e12:.2f}), gate drive {ic*1e9:.3f} nA | output resistance {(v/2-vo)/io/1e6:.2f} Mohm (ideal {1/(4*f*200e-12)/1e6:.2f}) | efficiency without clock generator {vo*io/(v*(ip+ic))*100:.1f} % | both phases on {both*100:.2f} %'
def clock(a):   # clock generator alone, loaded with the gate drivers and switches (flying capacitor removed)
    co,t,v,vb=a; h=[x for x in halver().split('\n') if not re.match(r'(XF\d|Cpar|XK\d)',x)]; T=float(os.environ.get('TEND','6e-3')); n=f'sck{co}{int(t)}{v}'.replace('.','_')
    d=run(n,f"""* clock
{lib2(co)}
.option gmin=1e-15 reltol=1e-3 abstol=1e-13 vntol=1e-6 itl1=500 itl4=100 method=gear klu cshunt=1e-15
.temp {t}
{chr(10).join(h)}
Vin vin 0 {v}
Vc vc 0 {v}
Vb vb 0 {vb}
X1 vin out vb vc halver
Vo out 0 {v/2}
Fq3 q3 0 Vc 1
Cq3 q3 0 100p
.ic v(q3)=0 v(x1.r1)=0 v(x1.r2)={v} v(x1.r3)=0 v(x1.top)={v} v(x1.bot)={v/2}
.tran 5u {T} 0 10u uic
.control
set num_threads=1
run
wrdata @OUT@ v(q3) v(x1.f1) v(x1.f2)
quit
.endc
.end
""",timeout=1500); t_=d[:,0]; q=d[:,1::2]; f=q[:,1]>v/2; up=np.where(~f[:-1]&f[1:])[0][1:]; assert len(up)>1,('too few cycles',q[-1]); D=t_[up[-1]]-t_[up[0]]; both=((q[:,1]>.3)&(q[:,2]>.3)).mean()
    return f'clock generator {co} {t}C {v}V bias {vb} V: {(len(up)-1)/D:.0f} Hz, takes {(q[up[-1],0]-q[up[0],0])*100e-12/D*1e9:.3f} nA with gate drive | both phases on {both*100:.2f} %'
if __name__=='__main__':
    # 20 kHz: loss per cycle does not depend on the rate; at the real 600-1200 Hz the runs take too long
    J=[('tt',37,1.8,20000,.864),('ss',20,1.62,20000,.774),('ff',45,1.98,20000,.954),('tt',37,1.8,20000,.881)]; K=[('tt',37,1.8,.298),('ff',45,1.98,.25),('ss',20,1.62,.33)]
    def g(j):
        try: return (one if len(j)==5 else clock)(j)
        except Exception as e: return str(j)+' ERR '+str(e)[-900:]
    L=J+K
    for x in ThreadPoolExecutor(3).map(g,[L[int(k)] for k in sys.argv[1:]] or L): print(x,flush=True)
