"""Whole classifier, transistor level, real beats: class currents and decision against the behavioural twin.
usage: t_full.py tag corner temp vdd seed n_beats [mc]     one ngspice run; power on, then a new beat every PER us"""
import sys,time; from sp import *; from chip import *; from net import *; from data import load
PER=2.0; T0=2.5
def beats(seed,n): # class-balanced draw from DS1 (N S V F)
    X,y,_,_,_,_=load(); g=np.random.default_rng(seed); return (lambda j:(X[j],y[j]))(np.array([g.choice(np.where(y==k%4)[0]) for k in range(n)]))
def weights(mc=None):
    z=np.load(HERE+'/results/weights.npz'); g=[z[k].astype(float) for k in ('gp','gn','g2')]
    if mc is not None: r=torch.Generator().manual_seed(mc); g=[spread(torch.tensor(q),SIGG,r).clamp(max=60e-6).numpy() for q in g]
    return g
def twin(x,g):
    n=Chip(0,g[0].shape[1])
    with torch.no_grad(): return n.currents(torch.tensor(x,dtype=torch.float32),tuple(torch.tensor(q,dtype=torch.float32) for q in g)).numpy()
def sim(tag,c,t,v,x,g,mc=None,one=False):
    n=len(x); F=feat_v(x[:,[0,1,2,3,4,5,6,7]]); L=[]
    for i in range(8):
        p=f'0 {F[0,i]:.5f}'
        for k in range(1,n): p+=f' {T0+(k-1)*PER+.0:.3f}u {F[k-1,i]:.5f} {T0+(k-1)*PER+.02:.3f}u {F[k,i]:.5f}'
        L.append(f'Vf{i} f{i} 0 pwl({p})')
    st=' '.join(f'{T0+k*PER-.12:.3f}u 0 {T0+k*PER-.11:.3f}u {v} {T0+k*PER-.05:.3f}u {v} {T0+k*PER-.04:.3f}u 0' for k in range(n)); end=T0+(n-1)*PER
    off=f' {end:.3f}u {v} {end+.01:.3f}u 0' if one else ''
    net=subckts()+'\n'+core(*g,probe=True)
    if mc is not None: net=mismatch(net,np.random.default_rng(mc))
    q=['i(vdda)','v(vcm)','v(vdd)']+[f'i(vm{k})' for k in range(5)]+[f'v(y{k})' for k in range(5)]+[f'v(h{j})' for j in range(64)]+[f'v(rn{i})' for i in range(9)]+[f'v(rp{i})' for i in range(9)]
    d=run(tag,f'* full\n{lib(c)}\n{OPT.replace("gear","trap") if c=="ff" else OPT} cshunt=1e-15\n.temp {t}\n{net}\nVdda vdda 0 {v}\nVref vref 0 .3\nVen en 0 pwl(0 0 .1u 0 .11u {v}{off})\nVstb stb 0 pwl(0 0 {st})\n'+'\n'.join(L)+f'\n.save {" ".join(q)}\n.tran 20n {end+(1 if one else .0)}u 0 20n uic\n.control\nset num_threads=1\nrun\nwrdata @OUT@ {" ".join(q)}\nquit\n.endc\n.end\n',timeout=5400)
    return d[:,0]*1e6,d[:,1::2]
if __name__=='__main__':
    tag,c,t,v,seed,n=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]); mc=int(sys.argv[7]) if len(sys.argv)>7 else None
    torch.set_num_threads(1); x,y=beats(seed,n); g=weights(mc); w=time.time(); T,D=sim(tag,c,t,v,x,g,mc); w=time.time()-w
    ref=twin(x,g)*1e6; at=lambda tt:np.array([np.interp(tt,T,D[:,k]) for k in range(D.shape[1])])
    S=np.array([at(T0+k*PER-.14) for k in range(n)]); E=np.array([at(T0+k*PER-.7) for k in range(n)]); Y=np.array([at(T0+k*PER-.02) for k in range(n)])[:,8:13]
    I=S[:,3:8]*1e6; dec=np.where((Y>v/2).sum(1)==1,Y.argmax(1),-1)
    np.savez(f'results/full_{tag}.npz',x=x,y=y,I=I,ref=ref,dec=dec,S=S,E=E,T=T,ivdd=D[:,0])
    s=np.sort(ref,1); print(f'{tag} {c} {t}C {v}V mc={mc} [{w:.0f}s] true {y} twin {ref.argmax(1)} chip {dec} | current rms err {np.sqrt(((I-ref)**2).mean()):.3f} uA of {ref.mean():.1f}, winner margin err max {np.abs((I-I.mean(1,keepdims=True))-(ref-ref.mean(1,keepdims=True))).max():.3f}, margins {np.round(s[:,-1]-s[:,-2],2)} | not settled 0.56 us earlier by {np.abs(S[:,3:8]-E[:,3:8]).max()*1e6:.3f} uA | supply {-np.mean(D[(T>2)&(T<2.35),0])*1e3:.3f} mA vcm {S[0,1]*1e3:.1f} mV',flush=True)
