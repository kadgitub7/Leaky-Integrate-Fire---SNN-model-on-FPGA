"""feature extractor alone (transistors) on real ECG; the amplifier is replaced by its verified model so that only the new circuit is under test. usage: t_fx.py record t0 T corner [name=value ...]"""
from sc import *; from fxckt import *; import time
SAVE='trig go vcm vb e0 e1 busy bd ps pr rm rr em f0 f1 f2 f3 f4 f5 f6 f7 vh h0 h1 m0 m1 q14 q69 q83 upd trk ck s0 s1 la lb rst i(vdd)'.split()
def ampseg(k,t0,T):   # amplifier + its follower (model), cut to the window
    fbase(k,.5); o=np.load(f'{R_}/rec/amp_{k}.npz')['o'][int(t0*FU):int((t0+T)*FU)].astype(float)*.985-.139; return o
def netl(k,t0,T,co='tt',temp=37,vdd=.9,p={},vh0=.438,core=None,extra='',lag=0.,rr1=None):
    o=ampseg(k,t0,T); t=np.arange(len(o))/FU; r=record(k)[1]; r=r[(r>t0+.03)&(r<t0+T-.12)]-t0+lag
    pu=[(0,0)]+sum([[(x,0),(x+5e-5,vdd),(x+2e-3,vdd),(x+2.05e-3,0)] for x in r],[]); pu=np.array(pu)
    top=lambda n:n if n in ('trig','go','vcm','vb','e0','e1') or n[:2]=='i(' else n
    pins='trig go vcm vb f0 f1 f2 f3 f4 f5 f6 f7'.split(); sv=' '.join(x if x[:2]=='i(' else f'v({x})' if x in pins else f'v(xf.{x})' for x in SAVE)
    rr0=.17*(rr1 if rr1 else .7); e=[vh0-.147]*2
    ic='.ic '+' '.join(f'v({a})={b:g}' for a,b in dict(vb=.3,vdd=vdd,vcm=e[0],ecg0=o[0,0],ecg1=o[0,1],go=0,f0=e[0],f1=e[0],f2=e[0],f3=e[0],f5=e[0],f6=e[0],f4=e[0],f7=e[0],**{'xf.'+a:b for a,b in dict(pv=vdd-.4,vh=vh0,h0=vh0,h1=vh0,e0=e[0],e1=e[0],m0=e[0],m1=e[0],g1=e[0],h7=e[0],busy=0,busyb=vdd,bd=0,bdb=vdd,idle=vdd,rr=rr0,em=rr0,b1=rr0,rm=0,rst=0,trk=vdd,upd=0,la=e[0],lb=e[0],b5=e[0],b2=e[0],b3=e[0],**{f'a{i}':e[0] for i in range(10)},**{f's{i}':vdd*(i==0) for i in range(10)},**{f'sb{i}':vdd*(i!=0) for i in range(10)}).items()}).items())
    return r,f"""* feature extractor
{lib(co)}
{SLOW.replace('gear','trap') if co=='ff' else SLOW}
.temp {temp}
{cells()}
{core or fxcore(p)}
Vdd vdd 0 {vdd}
I0 0 vb 95p
{DIO}
{pwl('e0','ecg0',t,o[:,0])}
{pwl('e1','ecg1',t,o[:,1])}
{pwl('tr','trig',pu[:,0],pu[:,1])}
Xf ecg0 ecg1 trig go f0 f1 f2 f3 f4 f5 f6 f7 vcm vb vdd 0 fxcore
{ic}
{extra}
.tran 1m {T} 0 1m uic
.control
set wr_singlescale
run
wrdata @OUT@ {sv}
quit
.endc
.end
"""
def mcnet(n,seed):   # flat copy of the extractor in which every transistor of the signal path, bias and delay cells has its own threshold shift
    from chip import mismatch; a=n.index('.subckt fi '); b=n.index('Vdd vdd 0'); L=n[a:b].split('\n'); i=next(k for k,x in enumerate(L) if x.startswith('.subckt fxcore')); j=next(k for k,x in enumerate(L) if x.startswith('.ends fxcore')); sub,body=L[:i],L[i+1:j]
    q=sub.index(next(x for x in sub if x.startswith('.subckt fdly'))); e=q+sub[q:].index('.ends'); D_=sub[q:e+1]; sub=sub[:q]+sub[e+1:]; nb=[]
    for k,x in enumerate(body):
        z=re.match(r'(.*) fdly cf=(\S+)$',x)
        if z: w=(float(z[2])*500)**.5; sub+=[y.replace(' fdly ',f' fdly{k} ').replace(' cf=1','').replace('{sqrt(cf*500)}',f'{w:.3f}') for y in D_]; x=f'{z[1]} fdly{k}'
        nb.append(x)
    name=None; S=[]
    for x in sub:   # named .ends, as the mismatch tool expects
        if x.startswith('.subckt'): name=x.split()[1]
        S.append(f'.ends {name}' if x.strip()=='.ends' else x)
    m_=mismatch('\n'.join(S+[x for x in nb if x[:1]!='*' and x]),np.random.default_rng(seed),skip=())
    m_=re.sub(r'(?m)^(X\S+ \S+) \S+ (.*)\nVX\S+ \S+ (\S+) (\S+)$',r'\1 \3 \2 delvto=\4',m_)   # threshold shifts as a device parameter: no extra nodes
    return (n[:a]+m_+'\n'+n[b:]).replace('\nXf ecg0','\n* Xf ecg0').replace('xf.','')
if __name__=='__main__':
    k,t0,T,co=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; kw=dict(a.split('=') for a in sys.argv[5:]); kw={a:float(b) for a,b in kw.items()}; mc=kw.pop('mc',None); env={a:kw.pop(a) for a in ('temp','vdd') if a in kw}; p=kw
    R=record(k)[1]; j=np.searchsorted(R,t0+.03); r,n=netl(k,t0,T,co,p=p,rr1=np.diff(R[max(0,j-12):j]).mean()-.0145,**env)
    if mc is not None:
        n=mcnet(n,int(mc))
    t=time.time(); nmx=f'fx_{k}_{co}'+(f'_mc{int(mc)}' if mc is not None else '')+''.join(f'_{a}{b:g}' for a,b in env.items())+os.environ.get('TAG',''); d=runt(nmx,n,T,timeout=5400); np.savez(f'{RUN}/{nmx}.npz',d=d,r=r)
    print(k,co,'steps',len(d),f'{time.time()-t:.0f} s, end {d[-1,0]:.3f}'); C={x:d[:,i+1] for i,x in enumerate(SAVE)}; tt=d[:,0]; at=lambda n,x:float(np.interp(x,tt,C[n]))
    E=lambda n:tt[1:][(C[n][1:]>.45)&(C[n][:-1]<=.45)]; print('trigger',r.round(4)); 
    for n in 'bd q14 q69 q83 go rst upd trk ps pr ck'.split(): print(n,E(n)[:8].round(4))
    print('supply nA',-np.trapezoid(C['i(vdd)'],tt)/tt[-1]*1e9,'vcm',at('vcm',T-.01),'vh',at('vh',T-.01),'vb',at('vb',T-.01))
    for g_ in E('go'): print(f'{g_:.4f}',' '.join(f'{f}={at(f,g_)*1e3:.1f}' for f in 'vcm f0 f1 f2 f3 f4 f5 f6 f7 rr em'.split()))
