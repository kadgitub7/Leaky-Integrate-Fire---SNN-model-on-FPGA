"""Whole chip (amplifier + detector) on every record, on stretches never used while designing: clean, with 11 uV input noise, and with transistor logic.
Usage: 16_all_records.py T0 [score | rec,rec,...]     T0 = start time in the record [s]; the first design (600 s) is scored in results/all_records_600_first_design.txt
Beats are scored from 1.2 s, after the start-up transient. Lag is the median over all clean beats (one trim per chip)."""
from top9 import *; import top9
T0=float(sys.argv[1]) if len(sys.argv)>1 else 900.; T=4.2; REC=sorted(set(DS1+DS2)-{102,104,107,217}); PRE='b%d_'%T0
def go(a):
    tag,r,noise,cosim=a; f=os.path.join(RUN,'%s%s_%d.pkl'%(PRE,tag,r)); t,v,ref=ecgseg(r,T0,T); mv=v/P8['G']; err=''
    if noise: w=resample_poly(np.random.default_rng(r).normal(0,1,3000),4,1)[:len(mv)]; mv=mv+w/w.std()*noise*1e-3
    for st in ('0.5m','0.37m','0.61m'):
        try: o=bench9('%s%s_%d'%(PRE,tag,r),t,mv,cosim=cosim,front=front(False),tmo=2500 if cosim else 5000,tol=TOL if cosim else 'reltol=1e-3 abstol=1e-14 vntol=5e-6 trtol=1',extra='.ic v(ecg)=.256',step=st); break
        except Exception as e: err=str(e)[-160:]
    else: return a,None,err
    pickle.dump(o,open(f,'wb')); return a,o,'%.0f s'%o['wall']
def score():
    G={}
    for tag in ('clean','n11','xtor'):
        for r in REC:
            f=os.path.join(RUN,'%s%s_%d.pkl'%(PRE,tag,r))
            if not os.path.exists(f): continue
            o=pickle.load(open(f,'rb')); _,_,ref=ecgseg(r,T0,T); e=final_err(o,ref,1.2); n=sum(1 for x in o['first'] if 1.2<x<T-.1 and abs(ref-x).min()>.15); G.setdefault(tag,{})[r]=(e,n,o['pW']/1e3)
    L=np.nanmedian(np.concatenate([x[0] for x in G['clean'].values()]))
    for tag,D in G.items():
        e=np.concatenate([x[0] for x in D.values()]); d=abs(e-L); ok=d[~np.isnan(d)]; print('%s: %d records, %d beats, missed %d, false %d | lag %.2f ms | within 1 ms %.1f%%, 1.5 ms %.1f%%, 2.8 ms %.1f%% | median dev %.2f P95 %.2f ms | %.1f nW'%(tag,len(D),len(e),np.isnan(e).sum(),sum(x[1] for x in D.values()),np.nanmedian(e),*[100*(d<=k).mean() for k in (1,1.5,2.8)],np.median(ok),np.percentile(ok,95),np.mean([x[2] for x in D.values()])))
        for r,(x,n,_) in D.items():
            if n or np.isnan(x).any() or (abs(x-L)>1).any(): print('   ',r,(x-L).round(2).tolist(),'false %d'%n if n else '')
if __name__=='__main__':
    m=sys.argv[2] if len(sys.argv)>2 else ''
    if m=='score': score(); sys.exit()
    J=[('clean',int(r),0,True) for r in m.split(',')] if m else [('clean',r,0,True) for r in REC]+[('xtor',r,0,False) for r in (100,106,208)]+[('n11',r,11,True) for r in REC]
    with ThreadPoolExecutor(6) as ex:
        for a,o,s in ex.map(go,J): print(*a[:2],'FAILED '+s if o is None else 'fires %s %s'%(o['fires'].round(3).tolist(),s),flush=True)
    score()
