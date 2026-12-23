"""30 pA reference: self-biased PMOS mirror, NFET pair 1:K, long triode NFET instead of a resistor (Oguey cell). No Vth dependence to first order.
MR = nR series L=99 W=0.42 devices, MD = nD of them; ID mirrored down 2:1. Startup handled separately."""
from build9 import *
def chain(tag,n,d,g): 
    s='';a=d
    for i in range(n): b='0' if i==n-1 else 'm%s%d'%(tag,i); s+=f'X{tag}{i} {a} {g} {b} 0 {N} L=99 W=0.42 nf=1\n'; a=b
    return s
def cell(nR,nD,Kp=8,vos=0.,vop=0.):
    """vos: NFET pair mismatch [mV], vop: PMOS mirror mismatch [mV]"""
    return f'''XP1 a p vdd vdd {PF} L=10 W=12 nf=1
XP2 p po vdd vdd {PF} L=10 W=12 nf=1
Vop po p {vop*1e-3}
XP3 g p vdd vdd {PF} L=10 W=12 nf=1
XP4 out p vdd vdd {PF} L=10 W=6 nf=1
XN1 a a 0 0 {N} L=10 W=4 nf=1
Vos ga a {vos*1e-3}
'''+''.join(f'XN2{k} p ga x 0 {N} L=10 W=4 nf=1\n' for k in range(Kp))+chain('R',nR,'x','g')+chain('D',nD,'g','g')
def run(name,nR,nD,corner='tt',temp=37,K_=8,**mm):
    n='ref_'+name; open(os.path.join(RUN,n+'.spice'),'w').write(f"""* oguey
.lib {LIB} {corner}
.option scale=1.0u gmin=1e-17 temp={temp} reltol=1e-4 abstol=1e-16 itl1=500
Vdd vdd 0 .9
Vo out 0 .31
{cell(nR,nD,K_,**mm)}
.nodeset v(p)=.45 v(a)=.32 v(g)=.55 v(x)=.05
.control
dc Vdd 1.0 .74 -.02
wrdata {n}.txt i(vo) v(g) v(x) v(p) i(vdd)
quit
.endc
.end
"""); r=subprocess.run([NG,'-b',n+'.spice'],capture_output=True,text=True,cwd=RUN,timeout=60).stdout
    f=os.path.join(RUN,n+'.txt')
    if not os.path.exists(f): return r[-600:]
    a=np.loadtxt(f); os.remove(f); return np.c_[a[:,0],a[:,1::2]]*[1,1,1,1,1,-1]

if __name__=='__main__':
    at=lambda o,v: float('nan') if isinstance(o,str) else float(np.interp(v,o[::-1,0],o[::-1,1]))*1e12
    def one(a):
        nR,nD=a; q=lambda nm,**k:run('r%d_%d_%s'%(nR,nD,nm),nR,nD,**k); T=q('tt'); n=at(T,.9)
        return 'nR %d nD %d | Iout %.1f pA supply %.0f | 0.81 V %+.0f%% 0.99 V %+.0f%% | 25C %+.0f%% 45C %+.0f%% | ss %+.0f%% ff %+.0f%% | NFET +1mV %+.0f%% PMOS +1mV %+.0f%%'%(nR,nD,n,np.interp(.9,T[::-1,0],T[::-1,5])*1e12,*[100*(x/n-1) for x in (at(T,.81),at(T,.99),at(q('t25',temp=25),.9),at(q('t45',temp=45),.9),at(q('ss',corner='ss'),.9),at(q('ff',corner='ff'),.9),at(q('n',vos=1.),.9),at(q('p',vop=1.),.9))])
    for s in ThreadPoolExecutor(2).map(one,[tuple(int(z) for z in a.split(',')) for a in sys.argv[1:]]): print(s,flush=True)
