"""Which mismatch term costs detection yield? Gate path is identical in v8/v9, so the fast 32-chip kernel applies. Same random chips, one term removed at a time."""
from model9 import *; import batch, importlib; mm=importlib.import_module('07_mismatch')
UP=1; D=with_ref(load_all(UP),UP); K=32
def run(ps): 
    T=np.zeros((K,3))
    for d in D: T+=batch.runK(d,ps,UP)[:,:3]
    return 100*T[:,0]/(T[:,0]+T[:,1]),100*T[:,0]/(T[:,0]+T[:,2])
ch=[]; 
for s in range(3): rng=np.random.default_rng(100+s); ch.append([mm.chip(rng) for _ in range(K)])
def test(nm,f):
    a=[run([f(c) for c in g]) for g in ch]; s=np.concatenate([x[0] for x in a]); p=np.concatenate([x[1] for x in a]); print('%-34s pass %3.0f%% (Se %3.0f%%, PPV %3.0f%%) min Se %.2f PPV %.2f'%(nm,((s>=99.4)&(p>=99)).mean()*100,(s>=99.4).mean()*100,(p>=99).mean()*100,s.min(),p.min()),flush=True)
z=lambda *k:(lambda c:{**c,**{x:P9[x] for x in k}}); rc=('f1','t2','SR','LK','t3','refr')
if __name__=='__main__':
    test('all mismatch',lambda c:dict(c)); test('no gate-comparator offset (oc)',z('oc')); test('no -h inverter offset (on)',z('on')); test('no high-pass offset (oh)',z('oh')); test('no threshold floor/ratio error',z('F','k0')); test('no RC / bias spread',z(*rc)); test('no oc, on, oh',z('oc','on','oh')); test('no oc, no RC spread',z('oc',*rc))
