"""pseudo-resistor I-V (two back-to-back diode PFETs, L=10 W=0.42, as in fe9) and follower / OTA curves of the frontend amplifier"""
from fx import *
P1='\n'.join(['Vx x 0 .39','Va a x 0',m('a','k','k','a','a',P,.42,10),m('b','k','k','x','x',P,.42,10)])
for co,T in (('tt',37),('ss',37),('ff',37),('tt',25)):
    d=run('pr',f"* pr\n{lib(co)}\n.option gmin=1e-20 abstol=1e-19 reltol=1e-5 vntol=1e-8\n.temp {T}\n{P1}\n.control\ndc Va -.3 .3 .005\nwrdata @OUT@ i(va)\nquit\n.endc\n.end\n"); np.save(f'results/pr_{co}_{T}.npy',d)
    print(co,T,'fA at -.3 -.1 -.02 .02 .1 .3 V:',[float(f'{-np.interp(v,d[:,0],d[:,1])*1e15:.3g}') for v in (-.3,-.1,-.02,.02,.1,.3)])
co='tt'
fe=v9('smt','nor2','nand2','inv','fe9'); fe='\n'.join(l for l in fe.split('\n') if not re.match(r'X(Rp|Rn|Cp|Cn|Cf|Cg|S)[a-z]? ',l) or 0)
d=run('otadc',f"""* amplifier open loop: ip driven, im at vr
{lib(co)}
.option gmin=1e-17 abstol=1e-15 reltol=1e-5 itl1=1000
.temp 37
{fe}
Vdd vdd 0 .9
I0 0 vb 95p
{DIO}
Xfe a b ecg por rs vb vdd 0 fe9
Vpor por 0 .9
Ei xfe.im 0 xfe.vr 0 1
Vd xfe.ip xfe.im 0
.nodeset v(xfe.vr)=.39 v(vb)=.298 v(xfe.x)=.26
.control
dc Vd -4m 4m .05m
wrdata @OUT@ v(xfe.out) v(ecg) v(xfe.vr) i(vdd)
quit
.endc
.end
"""); np.save('results/otadc.npy',d); o=d[:,1]; k=np.argmax(np.gradient(o,d[:,0]))
print('OTA peak gain',np.gradient(o,d[:,0]).max().round(0),'offset mV',d[k,0]*1e3); 
for v in (.05,.1,.15,.2,.3,.39,.5,.6,.7,.8,.85): j=np.argmin(abs(o-v)); print(f'out {o[j]:.3f} in {d[j,0]*1e3:.3f} mV ecg {d[j,3]:.3f}',end=' | ')
