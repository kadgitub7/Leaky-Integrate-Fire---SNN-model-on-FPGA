"""Whole chip (amplifier + detector) on every record, on a stretch never used while designing (from t = 600 s): clean and with 11 uV input noise.
Beats are scored from 1.2 s, after the start-up transient. Lag is the median over all clean beats (one trim per chip). all_* = logic in transistors too."""
from top9 import *; import top9
T0,T=600.,4.2; REC=sorted(set(DS1+DS2)-{102,104,107,217})
def go(a):
    tag,r,noise,cosim=a; f=os.path.join(RUN,'%s_%d.pkl'%(tag,r)); t,v,ref=ecgseg(r,T0,T); mv=v/P8['G']; err=''
    if noise: w=resample_poly(np.random.default_rng(r).normal(0,1,3000),4,1)[:len(mv)]; mv=mv+w/w.std()*noise*1e-3
    for st in ('0.5m','0.37m','0.61m'):
        try: o=bench9('%s_%d'%(tag,r),t,mv,cosim=cosim,front=front(False),tmo=2000 if cosim else 5000,tol=TOL if cosim else 'reltol=1e-3 abstol=1e-14 vntol=5e-6 trtol=1',extra='.ic v(ecg)=.256',step=st); break
        except Exception as e: err=str(e)[-160:]
    else: return a,None,err
    pickle.dump(o,open(f,'wb')); return a,o,'%.0f s'%o['wall']
def score(since=0):
    G={}
    for tag in ('all_clean','all_n11','all_xtor'):
        for r in REC:
            f=os.path.join(RUN,'%s_%d.pkl'%(tag,r))
            if not os.path.exists(f) or os.path.getmtime(f)<since: continue
            o=pickle.load(open(f,'rb')); _,_,ref=ecgseg(r,T0,T); e=final_err(o,ref,1.2); n=sum(1 for x in o['first'] if 1.2<x<T-.1 and abs(ref-x).min()>.15); G.setdefault(tag,{})[r]=(e,n,o['pW']/1e3)
    L=np.nanmedian(np.concatenate([x[0] for x in G['all_clean'].values()]))
    for tag,D in G.items():
        e=np.concatenate([x[0] for x in D.values()]); d=abs(e-L); ok=d[~np.isnan(d)]; print('%s: %d records, %d beats, missed %d, false %d | lag %.2f ms | within 1 ms %.1f%%, 1.5 ms %.1f%%, 2.8 ms %.1f%% | median dev %.2f P95 %.2f ms | %.1f nW'%(tag,len(D),len(e),np.isnan(e).sum(),sum(x[1] for x in D.values()),np.nanmedian(e),*[100*(d<=k).mean() for k in (1,1.5,2.8)],np.median(ok),np.percentile(ok,95),np.mean([x[2] for x in D.values()])))
        for r,(x,n,_) in D.items():
            if n or np.isnan(x).any() or (abs(x-L)>1).any(): print('   ',r,(x-L).round(2).tolist(),'false %d'%n if n else '')
if __name__=='__main__':
    if len(sys.argv)>1: score(float(sys.argv[1])); sys.exit()
    J=[('all_clean',r,0,True) for r in REC]+[('all_xtor',r,0,False) for r in (100,106,208)]+[('all_n11',r,11,True) for r in REC]; print(len(REC),'records')
    with ThreadPoolExecutor(6) as ex:
        for a,o,s in ex.map(go,J): print(*a[:2],'FAILED '+s if o is None else 'fires %s %s'%(o['fires'].round(3).tolist(),s),flush=True)
    score()
