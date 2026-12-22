"""Full-dataset (44 records, all beats) Monte Carlo of the circuit-equation model with PDK-derived mismatch. usage: chips threads"""
import sys,json; from batch import *
n,thr=int(sys.argv[1]),int(sys.argv[2]); UP=1; P=json.load(open(os.path.join(HERE,'design_params.json'))); P.update({a.split('=')[0]:float(a.split('=')[1]) for a in sys.argv if '=' in a}); D=with_ref(load_all(UP),UP); ex=ThreadPoolExecutor(thr); rng=np.random.default_rng(11)
# mV.um per device, from sky130 tt parameters: nfet vth0_slope 3.356 (+) voff_slope 7.0; pfet vth0_slope 5.856 (+) ~8 equivalent for nfactor_slope 0.1
AN,AP=math.hypot(3.356,7.0),math.hypot(5.856,8.0); AR=float(sys.argv[3]) if len(sys.argv)>3 else 1.   # AR: area multiplier on matched devices
ota=lambda wn,wp:math.sqrt(2)*math.hypot(AN/math.sqrt(wn),AP/math.sqrt(wp))      # input-referred OTA offset, 1 sigma [mV]
s5,sc=ota(16*AR,20*AR),ota(16*AR,16*AR); foll=AN/math.sqrt(16*AR)
SIG=dict(oh=s5,on=s5*math.sqrt(2),ol=math.sqrt(2*s5**2+sc**2)*P['t4']/.0195,oc=math.sqrt(sc**2+s5**2/2+2*foll**2)); print('1-sigma offsets [mV]',{k:round(v,2) for k,v in SIG.items()})
def chip(tc=.10,loc=.06,off=1.):
    g=rng.normal(0,tc); q=dict(P)                 # g: common capacitor x bias-current error of the die
    for k,s in (('f1',1),('t2',-1),('SR',1),('LK',1),('t3',-1),('refr',-1),('t4',-1)): q[k]=P[k]*math.exp(s*g+rng.normal(0,loc))
    q['F']=P['F']+rng.normal(0,foll*1.6)*off; q['F']=max(q['F'],1.); q['k0']=P['k0']*math.exp(rng.normal(0,.05)); q['G']=P['G']*(1+rng.normal(0,.02))
    for k,s in SIG.items(): q[k]=rng.normal(0,s)*off
    return q
def full(ps,noise=0.):
    out=[]
    for i in range(0,len(ps),K):
        b=ps[i:i+K]; b=b+[P]*(K-len(b)); nz=(np.random.default_rng(3).normal(0,noise,1<<18)).astype(np.float32) if noise else None
        out.append(np.array(list(ex.map(lambda d:runK(d,b,UP,nz),D)))[:,:len(ps[i:i+K])])
    return np.concatenate(out,1)   # (44,chips,6)
S=lambda t:(100*t[...,0]/(t[...,0]+t[...,1]),100*t[...,0]/(t[...,0]+t[...,2]))
A=full([chip() for _ in range(n)]); se,pp=S(A.sum(0))
print('MONTE CARLO %d chips: Se mean %.2f p5 %.2f min %.2f | PPV mean %.2f p5 %.2f min %.2f | yield Se>=99.4 %.0f%%, PPV>=99.0 %.0f%%, both %.0f%%'%(n,se.mean(),np.percentile(se,5),se.min(),pp.mean(),np.percentile(pp,5),pp.min(),(se>=99.4).mean()*100,(pp>=99).mean()*100,((se>=99.4)&(pp>=99)).mean()*100))
rs=np.array([d['rec'] for d in D]); wf=A[...,1].mean(1);wp=A[...,2].mean(1); print('mean FN by rec',[(int(rs[i]),round(wf[i])) for i in np.argsort(-wf)[:6]],'mean FP',[(int(rs[i]),round(wp[i])) for i in np.argsort(-wp)[:6]])
if len(sys.argv)>4: sys.exit()
T=[('nominal',P)]+[('gain x%.2f'%g,{**P,'G':P['G']*g}) for g in (.7,.8,.9,1.1,1.25,1.4)]+[('comp offset %+d mV'%o,{**P,'oc':float(o)}) for o in (-6,-4,-2,2,4,6)]+[('all RC x%.2f'%r,{**P,**{k:P[k]*r for k in ('t2','t3','refr','t4')},**{k:P[k]/r for k in ('f1','SR','LK')}}) for r in (.7,.85,1.18,1.4)]+[('phi %g'%f,{**P,'phi':f}) for f in (36.,42.)]
B=full([p for _,p in T]).sum(0)
for (nm,_),t in zip(T,B): print('%-20s Se %.2f PPV %.2f'%(nm,*S(t)))
for nz in (.005,.01,.02,.04): t=full([P],nz).sum(0)[0]; print('input noise %.0f uVrms   Se %.2f PPV %.2f'%(nz*1e3,*S(t)))
