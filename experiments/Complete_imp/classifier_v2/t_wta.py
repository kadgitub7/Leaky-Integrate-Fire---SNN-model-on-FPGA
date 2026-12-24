"""decision circuit alone: class 0 holds I0, class 3 steps from 20 uA below to I0+d; which outputs are high 1.0 us and 1.5 us later? d from -3 to 3 uA. usage: t_wta.py [job ...]"""
import sys; from sp import *; from chip import *; from concurrent.futures import ThreadPoolExecutor
D=np.array([-3,-2,-1.5,-1,-.7,-.4,-.2,-.05,.05,.2,.4,.7,1,1.5,2,3])
def one(a):
    co,t,v,mc,I0=a; n=len(D); pts='0 20u'; P1=2.
    for k,d in enumerate(D): pts+=f' {1+k*P1:.3f}u {I0-20}u {1+k*P1+.3:.3f}u {I0-20}u {1+k*P1+.35:.3f}u {I0+d}u {1+k*P1+P1-.02:.3f}u {I0+d}u'
    pts=pts.replace('0 20u',f'0 {I0-20}u',1); net='\n'.join([biasgen(),wta(),neuron(),driver(),sinkcell()])+f'\nXbg pb nb vdd biasgen\nXw i0 i1 i2 i3 i4 o0 o1 o2 o3 o4 pb nb vdd wta\nI0 i0 0 {I0}u\nI1 i1 0 {I0*.5}u\nI2 i2 0 {I0*.7}u\nI3 i3 0 pwl({pts})\nI4 i4 0 {I0*.5}u\n'
    if mc is not None: net=mismatch(net,np.random.default_rng(mc))
    d=run(f'wta{co}{t}{mc}{I0}',f'* w\n{lib(co)}\n{OPT} cshunt=1e-15\n.temp {t}\nVdd vdd 0 pwl(0 0 .1u {v})\n{net}\n.tran 10n {1+n*P1}u 0 20n uic\n.control\nrun\nwrdata @OUT@ v(o0) v(o3) v(xw.n0) v(xw.n3) v(xw.p0) v(xw.p3) v(nb)\nquit\n.endc\n.end\n')
    T=d[:,0]*1e6; q=d[:,1::2]; s=[]
    for w in (.65,1.35,1.6): s.append(''.join({(1,0):'0',(0,1):'3',(0,0):'-',(1,1):'B'}[tuple(int(np.interp(1+k*P1+w,T,q[:,c])>v/2) for c in (0,1))] for k in range(n)))
    return f'{co} {t}C {v}V mismatch {mc} I {I0} uA: 0.3 us after the step {s[0]} | 1.0 us {s[1]} | 1.25 us {s[2]}'
def offset(a):   # ramp class 3 through class 0 (2 uA/us, 24 uA in all): where does the decision change, and is exactly one output high all the time?
    co,t,v,mc,I0,x,y=a; net='\n'.join([biasgen(),wta()])+f'\nXbg pb nb vdd biasgen\nXw i0 i1 i2 i3 i4 o0 o1 o2 o3 o4 pb nb vdd wta\n'+'\n'.join(f'I{k} i{k} 0 pwl(0 {I0*.5}u .1u {I0*.5}u .11u {I0 if k==x else I0*.6}u)' if k!=y else f'I{k} i{k} 0 pwl(0 {I0-12}u 2u {I0-12}u 14u {I0+12}u)' for k in range(5))+'\n'
    if mc is not None: net=mismatch(net,np.random.default_rng(1000+mc))
    d=run(f'wo{co}{t}{mc}{I0}{x}{y}',f'* w\n{lib(co)}\n{OPT} cshunt=1e-15\n.temp {t}\nVdd vdd 0 pwl(0 0 .1u {v})\n{net}\n.tran 10n 14u 0 20n uic\n.control\nrun\nwrdata @OUT@ {" ".join(f"v(o{k})" for k in range(5))}\nquit\n.endc\n.end\n')
    T=d[:,0]*1e6; s=T>1.8; h=d[s][:,1::2]>v/2; T=T[s]; w=(h.sum(1)!=1); return co,mc,I0,(np.interp(.5,h[:,y].astype(float),T) if h[0,x] and h[-1,y] else np.nan)*2-16,np.sum(np.diff(T,prepend=T[0])[w])*1e3
if __name__=='__main__':
    if sys.argv[1:2]==['offset']:
        w=int(sys.argv[2]); J=[('tt',27,1.8,None,38,0,3),('ss',0,1.62,None,38,0,2),('ff',50,1.98,None,38,1,3)] if w==0 else [('tt',27,1.8,k,38,0,3) for k in range(w,17,2)]
        for x in map(offset,J): print('%s mismatch %s I %d uA: switches at %.2f uA, not one-hot for %.0f ns in all'%x,flush=True)
        sys.exit()
    J=[('tt',27,1.8,None,38),('tt',27,1.8,5,38),('tt',27,1.8,4,28),('ss',0,1.62,None,38),('ff',50,1.98,None,38),('tt',27,1.8,1,38),('tt',27,1.8,2,38),('tt',27,1.8,3,38)]
    def g(j):
        try: return one(j)
        except Exception as e: return str(j)+' ERR '+str(e)[-600:]
    print('d',D); 
    for x in ThreadPoolExecutor(3).map(g,[J[int(k)] for k in sys.argv[1:]] or J): print(x,flush=True)
