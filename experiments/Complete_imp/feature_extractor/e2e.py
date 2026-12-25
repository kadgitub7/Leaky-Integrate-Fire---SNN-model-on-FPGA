"""End to end, transistor level: MIT-BIH two-lead electrode voltages -> two amplifiers -> feature extractor (ideal trigger at the annotated R peak) -> classifier -> one-hot class.
stage 1 (seconds of ECG): both amplifiers + bias reference line + feature extractor.  stage 2 (microseconds): for every beat the full classifier wakes up on the capacitor voltages stage 1 left behind.
usage: e2e.py front record t0 T [corner]   |   e2e.py class run_name [corner]   -> results/e2e_*.txt"""
import warnings; warnings.filterwarnings('ignore')
from sc import *; from fxckt import *; from fe2 import fe2; import time
LET='NSVFQ'; PIN='trig go vcm vb f0 f1 f2 f3 f4 f5 f6 f7'.split(); SV=['v(trig)','v(go)','v(vcm)','v(vb)']+[f'v(f{i})' for i in range(8)]+[f'v(xf.{x})' for x in ('e0','e1','rr','em','m0','m1','g1','h7','b1','b2','b3','b5','busy','rm','ck')]+['v(ecg0)','v(o1)','i(vdd)','i(vd1)','i(vdf)']
def init(k,t0):   # what the running system holds just before t0, from the calibrated twin: RR memories, last beat's levels, timer, high-pass state
    R=record(k)[1]; j=int(np.searchsorted(R,t0)); feats(k,**V['fin']); H,E,m0,m1=ST[j]; e=fbase(k,'final',0.)[int(t0*FU)]; return dict(rr=H-.178*.0145,em=E-.178*.0145,m0=m0,m1=m1,rm=.178*max(0,t0-R[j-1]-.0145) if j else 0.,e0=e[0],e1=e[1])
def front_net(k,t0,T,co='tt',temp=37,vdd=.9,p={}):
    s,R,y=record(k); sel=(R>t0+.25)&(R<t0+T-.09); r=R[sel]-t0; lab=y[sel]; t,x0=ecg(k,t0,T,0); _,x1=ecg(k,t0,T,1); vh0=.43; e=vh0-.147; I=init(k,t0); I['rm']=I['rm']
    pu=np.array([(0,0)]+sum([[(a,0),(a+5e-5,vdd),(a+2e-3,vdd),(a+2.05e-3,0)] for a in r],[]))
    sl=np.cumsum(np.ones(10))
    ic='.ic v(vb)=.3 v(vdd)=%g v(vd1)=%g v(vdf)=%g v(vcm)=%g v(go)=0 '%(vdd,vdd,vdd,e)+' '.join(f'v(f{i})={e+(I["e0"] if i in (4,7) else 0):g}' for i in range(8))+' '+' '.join(f'v(xf.{a})={b:g}' for a,b in dict(pv=vdd-.4,vh=vh0,h0=vh0+I['e0']/.973,h1=vh0+I['e1']/.973,e0=e+I['e0'],e1=e+I['e1'],m0=e+I['m0'],m1=e+I['m1'],g1=e+I['e1'],h7=e+I['e0'],busy=0,busyb=vdd,bd=0,bdb=vdd,idle=vdd,rr=I['rr'],em=I['em'],b1=I['em'],rm=I['rm'],rst=0,trk=vdd,upd=0,updb=vdd,trkb=0,qu=vdd,**{'xu1.x':vdd-.05,'xu1.sb':0,'xu1.d':0},la=e+I['e0'],lb=e+I['e0'],b5=e+I['e0'],b2=e+I['m0'],b3=e+I['m1'],**{f'a{i}':e+I['e0'] for i in range(10)},**{f's{i}':vdd*(i==0) for i in range(10)},**{f'sb{i}':vdd*(i!=0) for i in range(10)}).items())
    i0=ics(0,x0[0]); i1=re.sub(r'v\(xfe1\.out\)=\S+ ','',ics(1,x1[0])).replace('v(ecg1)=0.256','v(o1)=0.391')
    n=f"""* end to end, stage 1: record {k} from {t0} s
{lib(co)}
{SLOW.replace('gear','trap') if co=='ff' else SLOW}
.temp {temp}
{v9('smt','nor2','nand2','inv','fe9')}
{fe2(14)}
{cells()}
{fxcore(p)}
Vdd vdd 0 {vdd}
Vd1 vd1 0 {vdd}
Vdf vdf 0 {vdd}
I0 0 vb 95p
{DIO}
{pwl('ep0','ep0',t,.3+x0/2)}
{pwl('en0','en0',t,.3-x0/2)}
{pwl('ep1','ep1',t,.3+x1/2)}
{pwl('en1','en1',t,.3-x1/2)}
{pwl('tr','trig',pu[:,0],pu[:,1])}
Xfe0 ep0 en0 ecg0 por0 rs0 vb vdd 0 fe9
Xfe1 ep1 en1 o1 por1 rs1 vb vd1 0 fe2
Xf ecg0 o1 trig go f0 f1 f2 f3 f4 f5 f6 f7 vcm vb vdf 0 fxcore
{ic}
{i0}
{i1}
{FORCE}
{presets(0)}
{presets(1).replace('xfe1.out','o1')}
.tran 1m {T} 0 1m uic
.control
set wr_singlescale
run
wrdata @OUT@ {' '.join(SV)}
quit
.endc
.end
"""; return n,r,lab,np.where(sel)[0]
def front(k,t0,T,co='tt',temp=37.,vdd=.9):
    t0=(round(t0*FU)+1e-4)/FU   # on the grid of the recording
    n,r,lab,idx=front_net(k,t0,T,co,temp,vdd); tag=f'e2e_{k}_{t0:.0f}_{co}'+('' if vdd==.9 else f'_{vdd:g}')+('' if temp==37 else f'_{temp:g}'); w=time.time(); d=runt(tag,n,T,timeout=4*3600); t=d[:,0]; C={q:d[:,i+1] for i,q in enumerate(SV)}
    G=C['v(go)']; go=t[1:][(G[1:]>.45)&(G[:-1]<=.45)&(t[1:]>.05)]; at=lambda q,x:np.interp(x,t,C[q]); T_=t[-1]
    st={q:at(q,go+2e-5) for q in SV}; pw=[-np.trapezoid(C[q],t)/T_*vdd*1e9 for q in ('i(vdd)','i(vd1)','i(vdf)')]
    np.savez(f'{R_}/{tag}.npz',r=r,lab=lab,idx=idx,go=go,rec=int(k),t0=t0,pw=pw,**{q:v for q,v in st.items()}); print(tag,f'{time.time()-w:.0f} s wall, simulated {T_:.2f} s, triggers {len(r)}, go pulses {len(go)}, delay go-R {((go-r)*1e3).round(1) if len(go)==len(r) else "?"} ms | power nW lead-1 amp {pw[0]:.2f}, lead-2 amp {pw[1]:.2f}, feature extractor {pw[2]:.2f}',flush=True)
if __name__=='__main__' and sys.argv[1]=='front': front(sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),*(sys.argv[5:6] or ['tt']))
def stage2(tag,co='tt',beats=None,H=64):
    """full classifier (1152 + 325 cells) on the voltages stage 1 left on the hold capacitors, through the real switches"""
    from clsys import build,iface,PF; import torch; from t_full import twin; from net import Chip; from cells import c as cap_; torch.set_num_threads(1)
    z=np.load(f'{R_}/{tag}.npz'); w=np.load(f'{R_}/weights.npz'); g=[w[q].astype(float) for q in ('gp','gn','g2')]; c,h=iface(); sub,body=build(g,c,h,probe=True); out=[]
    CAPS=[('f0','z_b1',2),('z_rr','0',8),('f1','z_b3',1),('z_g1','0',6),('f2','z_rr',1),('f3','z_b5',2),('z_sl','0',4),('z_la','0',.05),('f4','0',2),('f5','z_b2',1),('f6','z_h7',1),('z_h7','0',2),('f7','0',6),('vref','0',50)]
    SW='\n'.join(sum([[m(f'q{i}n',b_,'vdd09',a_,'0',N,.42 if i in (1,4) else 4,.5),m(f'q{i}p',b_,'0',a_,'vdd09',PF,.42 if i in (1,4) else 4,.5)] for i,(a_,b_) in enumerate((('z_b1','z_rr'),('z_b3','z_g1'),('z_b5','z_la'),('z_la','z_sl'),('z_b2','f7')))],[])+[m('qe1','z_b3','en','z_g1','0',N,.42,.5),m('qe4','z_b2','en','f7','0',N,.42,.5)])
    for b in range(len(z['go'])) if beats is None else beats:
        v={f'f{i}':z[f'v(f{i})'][b] for i in range(8)}; v.update(vref=z['v(vcm)'][b],z_b1=z['v(xf.b1)'][b],z_rr=z['v(xf.rr)'][b],z_b3=z['v(xf.b3)'][b],z_g1=z['v(xf.g1)'][b],z_b5=z['v(xf.b5)'][b],z_la=z['v(xf.b5)'][b],z_sl=z['v(xf.b5)'][b],z_h7=z['v(xf.h7)'][b],z_b2=z['v(xf.b2)'][b])
        q=['v(vref)']+[f'v(f{i})' for i in range(8)]+['v(vcmi)' if 0 else 'v(vcm)','v(en)','v(stb)']+[f'i(vm{k})' for k in range(5)]+[f'v(y{k})' for k in range(5)]+['i(vdda)','i(v9)']; hold='\n'.join(f"Bz{k} {a} 0 I='1e-4*(v({a})-{x:.6f})*(time<9.5e-6 ? 1 : 0)'" for k,(a,x) in enumerate(v.items()))
        d=run(f'{tag}_b{b}'+os.environ.get('TAG','')+('' if co=='tt' else co),f'* end to end, stage 2\n{lib(co)}\n{__import__("sp").OPT if co!="ff" else __import__("sp").OPT.replace("gear","trap")} cshunt=1e-15\n.temp 37\n{sub}\n{body}\nXseq go en stb vdd09 vdda seq\nVdda vdda 0 pwl(0 0 1u 1.8)\nV9 vdd09 0 pwl(0 0 1u '+os.environ.get('V09','.9')+')\nVg go 0 pwl(0 0 10u 0 10.05u .9)\n'+'\n'.join(cap_(f'cc{k}',a,b_,x*1000) for k,(a,b_,x) in enumerate(CAPS))+f'\n{SW}\n{hold}\n.save {" ".join(q)}\n.tran 20n 14.5u 0 50n uic\n.control\nrun\nwrdata @OUT@ {" ".join(q)}\nquit\n.endc\n.end\n',timeout=5000)
        t=d[:,0]*1e6; D=d[:,1::2]; ts=t[(D[:,11]>.9)&(t>10)][0]; a=np.array([np.interp(ts,t,D[:,j]) for j in range(D.shape[1])]); y=np.array([np.interp(14.4,t,D[:,17+j]) for j in range(5)]); on=(t>9.9)&(t<14.4); E=np.trapezoid(-D[on,22],t[on])*1.8e3+np.trapezoid(-D[on,23],t[on])*.9e3; I=a[12:17]*1e6
        X=np.array([a[1+i]-a[0] for i in range(8)]); x=prep(X[None],c,h); T_=twin(x,g)[0]*1e6; dec=[j for j in range(5) if y[j]>.9]; out.append((int(z['lab'][b]),dec,int(T_.argmax()))); s=np.sort(I)
        print(f"{tag} beat {b}: true {LET[int(z['lab'][b])]} | chip {''.join(LET[j] for j in dec) or '-'} | twin from the same voltages {LET[int(T_.argmax())]} | currents uA {I.round(1)} margin {s[-1]-s[-2]:.1f} | wake-up shift mV {np.round((X-np.array([v[f'f{i}']-v['vref'] for i in range(8)]))*1e3,1)} | {E:.2f} nJ, answer after {ts-10:.2f} us",flush=True)
    return out
if __name__=='__main__' and sys.argv[1]=='class': stage2(sys.argv[2],sys.argv[3] if len(sys.argv)>3 else 'tt',[int(q) for q in sys.argv[4].split(',')] if len(sys.argv)>4 else None)
def mono(k,t0,T,co='tt'):
    """one netlist, one run: electrodes -> amplifiers -> feature extractor -> classifier -> class. The only inputs are the two ECG leads, the supplies, the bias current and the trigger."""
    from clsys import build,iface; t0=(round(t0*FU)+1e-4)/FU; n,r,lab,idx=front_net(k,t0,T,co); w=np.load(f'{R_}/weights.npz'); c,h=iface(); sub,body=build([w[q].astype(float) for q in ('gp','gn','g2')],c,h)
    a,b=[set(re.findall(r'(?m)^\.subckt (\S+)',q)) for q in (n,sub)]; assert not a&b,a&b
    fp=' '.join(f'f{i}' for i in range(8)); ys=' '.join(f'y{i}' for i in range(5))
    n=n.replace('vcm vb vdf 0 fxcore',f'vcm vb vdf en fxcore\n.subckt clschip {fp} vref go en {ys} vdd09 vdda\nXseq go en stb vdd09 vdda seq\n{body}\n.ends clschip\nXc {fp} vcm go en {ys} vdf vdda clschip\nVdda vdda 0 pwl(0 0 100u 1.8)').replace(cells(),cells()+'\n'+sub)
    extra=ys.split()+['en']; q=SV+[f'v({x})' for x in extra]+['i(vdda)']; n=n.replace(' '.join(SV),' '.join(q)); tag=f'mono_{k}_{t0:.0f}_{co}'; w_=time.time(); d=runt(tag,n,T,timeout=8*3600); t=d[:,0]; C={x:d[:,i+1] for i,x in enumerate(q)}; np.savez(f'{R_}/rec/{tag}.npz',d=d,q=q)
    E=-np.trapezoid(C['i(vdda)'][t>.35],t[t>.35])*1.8e9; y=[C[f'v(y{i})'][-1] for i in range(5)]; g_=t[1:][(C['v(go)'][1:]>.45)&(C['v(go)'][:-1]<=.45)&(t[1:]>.05)]
    print(tag,f'{time.time()-w_:.0f} s wall | trigger at {r}, go at {g_.round(5)} | true {"".join(LET[i] for i in lab)} | class lines y0..y4 {np.round(y,2)} -> {"".join(LET[i] for i in range(5) if y[i]>.9)} | 1.8 V energy {E:.2f} nJ',flush=True)
if __name__=='__main__' and sys.argv[1]=='mono': mono(sys.argv[2],float(sys.argv[3]),float(sys.argv[4]))
