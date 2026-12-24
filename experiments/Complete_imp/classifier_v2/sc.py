"""1.8 V -> ~0.89 V switched-capacitor halver for the frontend, SKY130 devices only. Replaces the linear regulator, which burns as much as it delivers.
Flying capacitor: in series between vin and out, then in parallel with out, about 1000 times a second. Clock: ring starved by the frontend's own bias line vb. A native follower holds out near 0.6 V until the clock runs."""
import sys; from t_ref import *; from cells import m,r,c,N,P,NL
PH='sky130_fd_pr__pfet_01v8_hvt'; REF='../../rpeak_detector_v9/spice/rpeak_chip_v9.spice'
def iref():   # the frontend's bias reference, copied as it is (sizes given units, W above the largest bin split in parallel)
    t=open(os.path.join(HERE,REF)).read(); b=t[t.index('.subckt iref9'):]; b=b[:b.index('.ends')+5]; o=[]
    for x in b.split('\n'):
        k=re.match(r'(X\S+ .*sky130\S+fet\S+) L=(\S+) W=(\S+) nf=1',x)
        if k: w,l=float(k[3]),float(k[2]); n=int(np.ceil(w/7)); o+=[k[1].replace(k[1].split()[0],k[1].split()[0]+f'_{i}',1)+f' w={w/n:g}u l={l:g}u' for i in range(n)]
        elif x[:1]!='*': o.append(x)
    return '\n'.join(o)
def halver(cf=200e3,cr=4,start=True):   # vin feeds the switches, vc the clock and drivers (same supply, separate only to see each current)
    inv=lambda n,a,q,wp=.42,wn=.42,l=.5:[m('P'+n,q,a,'vc','vc',PH,wp,l),m('N'+n,q,a,'0','0',N,wn,l)]
    st=lambda n,a,q,w,l,k=1:[m('P'+n,q,a,'vc','vc',PH,.42,.5),m('N'+n,q,a,'t'+n,'0',N,.42,.5),*[m(f'T{n}{i}','t'+n,'vb','0','0',N,w,l) for i in range(k)]]   # current-starved inverter
    L=st('1','r3','r1',.42,40)+st('2','r1','r2',.42,40)+st('3','r2','r3',.42,40)+[c(f'R{i}',f'r{i}','0',cr) for i in (1,2,3)]                  # ring
    L+=st('4','r3','b1',.84,40)+st('5','b1','b2',2,4)+st('6','b2','b3',5,4,4)+inv('7','b3','ck',l=8)+inv('8','ck','ckb')                         # slow edge made fast in steps, so no stage burns crowbar current
    nor=lambda n,a,b,q:[m('Pu'+n,'y'+n,a,'vc','vc',PH,.84,.5),m('Pw'+n,q,b,'y'+n,'vc',PH,.84,.5),m('Nu'+n,q,a,'0','0',N,.42,.5),m('Nw'+n,q,b,'0','0',N,.42,.5)]
    L+=nor('1','ck','d2','x1')+nor('2','ckb','d1','x2')                                                                                     # non-overlapping phases
    for k in '12': L+=inv('a'+k,'x'+k,'xb'+k)+inv('b'+k,'xb'+k,'f'+k,1,.5)+inv('c'+k,'f'+k,'fb'+k,1,.5)+inv('d'+k,'fb'+k,'d'+k)
    L+=[m('S1','top','fb1','vin','vin',PH,1,.35),m('S2','bot','f1','out','0',N,1,.5),m('S3','top','f2','out','0',N,1,.5),m('S4','bot','f2','0','0',N,1,.5)]
    L+=[c(f'F{i}','top','bot',cf/4) for i in range(4)]+[f'Cpar bot 0 {cf*.01:.0f}f']                                                          # 1 % stray of the bottom plate (estimate from metal-3 to substrate capacitance)
    if start: s=['vin','k1','k2','k3','k4','0']; L+=[m(f'K{i}',s[i+1],s[i+1],s[i],s[i],P,.42,4) for i in range(5)]+[f'XK9 vin k3 out 0 {NV} w=1u l=8u']                           # start-up: 2/5 of vin on a native follower
    return '\n'.join(['.subckt halver vin out vb vc']+L+['.ends halver'])
def eff(a):   # currents from charge meters (Fq/Cq) inside the simulation; summing the printed spikes afterwards is wrong by 10 % and more.
    # steady state without waiting for the output to settle: hold the output at a set voltage, read the current that flows into it
    co,t,v,vo,vb=a; T=float(os.environ.get('TEND','12e-3')); start=os.environ.get('NOSTART') is None
    d=run(f'sc{co}{t}{v}{vo}'.replace('.','_'),f"""* halver, output held
{lib2(co)}
.option gmin=1e-15 reltol=5e-3 abstol=1e-12 vntol=1e-5 itl1=500 itl4=100 method=gear maxord=2 klu cshunt=1e-15
.temp {t}
{halver(start=start)}
Vin vin 0 {v}
Vc vc 0 {v}
Vb vb 0 {vb}
X1 vin out vb vc halver
Vo out 0 {vo}
Fq1 0 q1 Vo 1
Fq2 q2 0 Vin 1
Fq3 q3 0 Vc 1
Cq1 q1 0 100p
Cq2 q2 0 100p
Cq3 q3 0 100p
.ic v(q1)=0 v(q2)=0 v(q3)=0 v(x1.r1)=0 v(x1.r2)={v} v(x1.r3)=0 v(x1.top)={vo} v(x1.bot)=0
.tran 5u {T} 0 20u uic
.control
set num_threads=1
run
wrdata @OUT@ i(vo) i(vin) v(x1.r3) v(x1.f1) v(x1.f2) v(x1.top) v(x1.bot) v(x1.b1) v(x1.b2) v(x1.b3) v(x1.ck) i(vc) v(q1) v(q2) v(q3)
quit
.endc
.end
""",timeout=5000); t_=d[:,0]; q=d[:,1::2]; f=q[:,3]>v/2; up=np.where(~f[:-1]&f[1:])[0]; up=up[t_[up]>T*.2]; assert len(up)>2,('no clock',q[-1])
    s=slice(up[0],up[-1]); D=np.ptp(t_[s]); ch=lambda k:(q[up[-1],k]-q[up[0],k])*100e-12/D; io,ip,ic=ch(12),ch(13),ch(14); iin=ip+ic; both=((q[s][:,3]>.3)&(q[s][:,4]>.3)).mean()
    return f'{co} {t}C {v}V bias {vb} V, out held at {vo} V: clock {(len(up)-1)/D:.0f} Hz, delivers {io*1e9:.2f} nA, takes {ip*1e9:.2f} nA + clock and drivers {ic*1e9:.2f} nA | efficiency {vo*io/(v*iin)*100:.1f} % at this current, {vo*16e-9/(v*(ip-io/2+ic+8e-9))*100:.1f} % at 16 nA | own use {(iin*v-io*v/2)*1e9:.2f} nW, output resistance {(v/2-vo)/io/1e6:.2f} Mohm | phases overlap {both*100:.2f} %'
def one(a):
    co,t,v,il=a; T=float(os.environ.get('TEND','2.5')); sm=os.environ.get('CO','20n')
    d=run(f'sc{co}{t}{v}{il}'.replace('.','_'),f"""* halver
{lib2(co)}
.option gmin=1e-17 reltol=1e-3 abstol=1e-14 chgtol=1e-16 itl1=500 itl4=100
.temp {t}
{halver()}
{iref()}
Vin vin 0 pwl(0 0 10m {v})
X1 vin out vb vin halver
Xi vb su out out out 0 out 0 iref9
{chr(10).join(m(f'b{i}','vb','vb','0','0',N,.42,20) for i in range(3))}
Cout out 0 {sm}
Il out 0 pwl(0 0 .8 0 .9 {il}n)

.tran 20u {T} 0 50u uic
.control
set num_threads=1
run
wrdata @OUT@ v(out) i(vin) v(vb) v(x1.r3) v(x1.f1) v(x1.f2) v(x1.top) v(x1.bot) v(su)
quit
.endc
.end
""",timeout=1500); t_=d[:,0]; q=d[:,1::2]; f=q[:,4]>v/2; up=np.where(~f[:-1]&f[1:])[0]; up=up[t_[up]>T-.8]; n=len(up)
    s=slice(up[0],up[-1]) if n>3 else slice(np.searchsorted(t_,T-.8),None); D=np.ptp(t_[s]); av=lambda y:np.trapezoid(y[s],t_[s])/D; o=av(q[:,0]); iin=-av(q[:,1]); both=((q[s][:,4]>.3)&(q[s][:,5]>.3)).mean()
    return f'{co} {t}C {v}V load {il} nA: clock {(n-1)/D:.0f} Hz | out {o*1e3:.1f} mV, ripple {np.ptp(q[s][:,0])*1e3:.1f} mV ({sm}F) | input {iin*1e9:.2f} nA = {iin*v*1e9:.1f} nW | efficiency {av(q[:,0])*il/(iin*1e9*v)*100:.1f} % | vb {av(q[:,2])*1e3:.0f} mV | phases overlap {both*100:.2f} % | out at .1/.3/.7 s {np.interp([.1,.3,.7],t_,q[:,0]).round(2)}'
if __name__=='__main__':
    def g(j):
        try: return eff(j)
        except Exception as e: return str(j)+' ERR '+str(e)[-700:]
    J=[('tt',37,1.8,.86,.298),('tt',37,1.8,.88,.298),('ss',20,1.62,.77,.33),('ff',45,1.98,.95,.25),('tt',37,1.62,.77,.298),('tt',37,1.98,.95,.298)]
    for x in ThreadPoolExecutor(2).map(g,[J[int(k)] for k in sys.argv[1:]] or J): print(x,flush=True)
