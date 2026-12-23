"""Transistor-level validation queue (resumable). Segments start at t=300 s, fixed before seeing results (same as v8)."""
import pickle; from build9 import *; from concurrent.futures import as_completed
HARD=(100,113,203,207,208,210); J=[('ft',r,1.6,dict(cosim=False,step='20u',tmo=3000),t0) for r,t0 in ((113,301.4),(208,302.),(111,300.))]
J+=[('co',r,1.6,{},t0) for r,t0 in ((113,301.4),(208,302.),(111,300.))]
J+=[('all',r,5.,{},300.) for r in ALL]
for nm,kw in (('vlo',dict(vdd=.81)),('ss',dict(corner='ss')),('ff',dict(corner='ff')),('t25',dict(temp=25)),('t45',dict(temp=45)),('vhi',dict(vdd=.99)),('ilo',dict(iref=24e-12)),('ihi',dict(iref=36e-12))): J+=[(nm,r,3.2,kw,300.) for r in HARD]
def go(a):
    tag,r,T,kw,t0=a; f=os.path.join(CACHE,'v9_%s_%d.pkl'%(tag,r))
    if os.path.exists(f): return a,'have'
    t,v,_=ecgseg(r,t0,T); e='?'
    for st in ([kw['step']] if 'step' in kw else ['0.5m','0.37m','0.61m']):
        try: o=bench9('v_%s_%d'%(tag,r),t,v,**{'tmo':700,**kw,'step':st}); break
        except Exception as x: e=str(x)[-200:]
    else: return a,'FAILED '+e
    pickle.dump({k:o[k] for k in ('fires','first','pW','wall')}|{'t0':t0,'T':T,'wave':{k:o[k].astype(np.float32) for k in ('t','e','vth','ew','q','s','d','cz','refr','win')},'ecg':(t,v)},open(f,'wb')); return a,'ok wall %.0f P %.0f'%(o['wall'],o['pW'])
if __name__=='__main__':
    [domref(d,4) for d in load_all(4)]
    with ThreadPoolExecutor(7) as ex:
        for i,fu in enumerate(as_completed([ex.submit(go,a) for a in J])): a,m=fu.result(); print(i+1,'/',len(J),a[0],a[1],m,flush=True)
    print('QUEUE DONE')
