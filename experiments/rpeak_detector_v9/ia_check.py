"""Existing complete_frontend/ia.spice on a proper bench: differential AC gain, bandwidth, input noise 0.5-150 Hz, current."""
from build9 import *
F=os.path.join(ROOT,'experiments','frontend_optimization','complete_frontend','ia.spice')
def bench_ia(sub,call,name,extra='',vb=.35,corner='tt',temp=37,vdd=.9,vr=.3,pr='',ns='.nodeset v(x1.ni_p)=.3 v(x1.ni_n)=.3 v(out)=.3 v(x1.net1)=.45 v(x1.tail)=.06'):
    open(os.path.join(RUN,name+'.spice'),'w').write(f"""* ia
.lib {LIB} {corner}
.option scale=1.0u gmin=1e-16 temp={temp} reltol=1e-4 abstol=1e-16 itl1=2000 rshunt=1e15
{ns}
{sub}
Vdd vdd 0 {vdd}
Vb vb 0 {vb}
Vr vr 0 {vr}
Vcm cm 0 {vr}
Vp p cm dc 0 ac 0.5
Vn n cm dc 0 ac -0.5
{call}
Cl out 0 5p
{extra}
.control
op
print v(out) v(x1.ni_p) v(x1.ni_n) v(x1.tail) v(x1.net1) i(vdd) i(vb) i(vr) {pr}
ac dec 20 0.01 10k
meas ac pk max vm(out)
meas ac g1 find vm(out) at=1
meas ac g20 find vm(out) at=20
meas ac g100 find vm(out) at=100
let h=pk/1.414
meas ac fh when vm(out)=h fall=last
meas ac fl when vm(out)=h rise=1
noise v(out) Vp dec 20 0.5 150
print onoise_total
setplot noise1
print onoise_spectrum[0] onoise_spectrum[26] onoise_spectrum[length(onoise_spectrum)-1]
quit
.endc
.end
"""); r=subprocess.run([NG,'-b',name+'.spice'],capture_output=True,text=True,cwd=RUN,timeout=100); return '\n'.join(l for l in (r.stdout+r.stderr).split('\n') if re.search(r'=|rror|ail',l) and 'TEMP' not in l and 'Reference' not in l)
if __name__=='__main__':
    for vb in (.35,.40): print('vbias',vb); print(bench_ia(open(F).read(),'X1 p n out vdd 0 vb vr ia','ia_old',vb=vb))
