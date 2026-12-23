"""Can a slope-sign edge flip the idle ARM latch through the transmission gates? Logic of the final netlist alone,
gate/refr/rst held low, sp driven rail to rail with edges from 5 ns to 20 us, steps <= 2 ns (fast) .. 0.2 us (slow)."""
import json; from spice_tools import *
S_=sizing(json.load(open(os.path.join(HERE,'design_params.json')))); full=netlist(S_,False)
subs=full[:full.index('.subckt rpeak_detector_v8')]; logic=full[full.index('* ---- 8.'):full.index('* ---- 9.')]
def go(a):
    corner,temp,vdd,tr,armed=a; nm='ld_%s_%g_%g_%g_%d'%(corner,temp,vdd,tr*1e9,armed); hold=max(20*tr,4e-6); st=min(tr/5,2e-7); T=1e-5+4*(hold+tr)
    pts=[(0,0)]; x=1e-5
    for k in range(4): pts+=[(x,vdd*(k%2)),(x+tr,vdd*(1-k%2))]; x+=tr+hold
    deck=f"""* {nm}
.lib {LIB} {corner}
.option scale=1.0u method=gear reltol=1e-4 abstol=1e-15 vntol=1e-6 gmin=1e-15 temp={temp}
Vdd vdd 0 {vdd}
Iref 0 vb {IU}
XMb vb vb 0 0 sky130_fd_pr__nfet_01v8 L=20 W=0.42 nf=1
Vg gate 0 0
Vr refr 0 0
Vrs rst 0 0
Vsp sp 0 pwl({' '.join('%.9g %.6g'%p for p in pts)})
{subs}
{logic.replace(' vss',' 0')}
.ic v(arm)=0 v(armb)={vdd} v(ct)={vdd} v(vb)=.2
.tran {st:.3g} {T:.6g} 0 {st:.3g} uic
.control
set wr_singlescale
run
wrdata {nm}.txt v(arm) v(armb) v(fire) v(same) v(sp)
quit
.endc
.end
"""
    f=os.path.join(RUN,nm); os.path.exists(f+'.txt') and os.remove(f+'.txt'); open(f+'.spice','w').write(deck); r=subprocess.run([NG,'-b',nm+'.spice'],capture_output=True,text=True,cwd=RUN,timeout=400)
    if not os.path.exists(f+'.txt'): return a,(r.stdout+r.stderr)[-600:]
    o=np.loadtxt(f+'.txt'); q=o[:,0]>9e-6; return a,'steps %d | end %.1f of %.1f us | ARM peak %.1f mV, ARMB dip %.1f mV, FIRE peak %.1f mV | sp swing %.2f'%(len(o),o[-1,0]*1e6,T*1e6,o[q,1].max()*1e3,(vdd-o[q,2].min())*1e3,o[q,3].max()*1e3,np.ptp(o[q,5]))
J=[('tt',37,.9,tr,0) for tr in(5e-9,1e-7,2e-6,2e-5)]+[(c,t,v,5e-9,0) for c,t,v in(('ss',37,.9),('ff',37,.9),('tt',37,.81),('tt',37,.99),('tt',25,.9),('tt',45,.9))]
if __name__=='__main__':
    for a,r in ThreadPoolExecutor(6).map(go,J): print('%s %g C %.2f V edge %.3g us:'%(a[0],a[1],a[2],a[3]*1e6),r,flush=True)
