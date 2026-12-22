"""Transistor-level logic (sections 8+9: latches, slope memory, timeout, refractory) on its own at <=0.25 us steps.
Timers scaled /100 (rst delay /20) so five beats' worth of events fit in 11.5 ms. Slow 20 us input edges."""
import re; from spice_tools import *
P=json.load(open(os.path.join(HERE,'design_params.json'))); s=sizing(P); s['WC7']/=10; s['WCT']/=10; t=netlist(s,False)
lib=t[:t.index('.subckt rpeak_detector_v8')]; body=t[t.index('* ---- 8.'):].replace('W=32 L=32','W=7 L=7').replace('.ends','')
def pwl(ev,v0,w=20e-6):
    o=[(0,v0)];v=v0
    for x in ev: o+=[(x*1e-3-w/2,v),(x*1e-3+w/2,.9-v)];v=.9-v
    return ' '.join('%.7g %g'%p for p in o)
G=[1.5,2.0,2.5,2.9,3.6,4.4,7.0,7.2,11.0,11.4]; S=[.3,.5,.7,.9,1.2,1.8,2.7,4.3,4.6,4.8,11.2]   # ms toggles
K='gate sp arm fire refr rst sl ct'.split()
os.makedirs(RUN,exist_ok=True); open(os.path.join(RUN,'logic.spice'),'w').write(f"""* logic check
.lib {LIB} tt
.option scale=1.0u method=gear reltol=0.002 abstol=1e-14 vntol=1e-5 gmin=1e-15 cshunt=1e-15 itl4=100 temp=37
{lib}
Vdd vdd 0 0.9
Vss vss 0 0
Iref 0 vb 30e-12
XMb vb vb 0 0 sky130_fd_pr__nfet_01v8 L=20 W=0.42 nf=1
Cvb vb 0 5p
.ic v(vb)=0.31 v(cr)=0 v(ct)=0.9 v(arm)=0 v(armb)=0.9
Vg gate 0 pwl({pwl(G,0)})
Vs sp 0 pwl({pwl(S,0)})
{body}
.tran 0.25u 12m 0 0.25u uic
.control
set wr_singlescale
run
wrdata logic.txt {' '.join('v(%s)'%k for k in K)}
quit
.endc
.end
""")
r=subprocess.run([NG,'-b','logic.spice'],capture_output=True,text=True,cwd=RUN); a=np.loadtxt(os.path.join(RUN,'logic.txt')) if os.path.exists(os.path.join(RUN,'logic.txt')) else sys.exit(r.stdout[-800:]+r.stderr[-800:])
T=a[:,0]*1e3; o=dict(zip(K,a[:,1:].T)); up=lambda k:T[1:][(o[k][:-1]<.45)&(o[k][1:]>=.45)&(T[1:]>.05)].round(3); dn=lambda k:T[1:][(o[k][:-1]>=.45)&(o[k][1:]<.45)&(T[1:]>.05)].round(3)
print('simulated to %.2f ms, %d steps'%(T[-1],len(T))); print('arm rises ',up('arm')); print('fire      ',up('fire'),' expected 1.8, 4.3, 7.0+timeout, 11.2'); print('refr falls',dn('refr'),'widths',(dn('refr')-up('refr')[:len(dn('refr'))]).round(3))
