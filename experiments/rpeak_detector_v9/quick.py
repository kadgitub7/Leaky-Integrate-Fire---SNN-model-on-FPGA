"""Quick transistor-level timing check: rec[,rec..] [key=value overrides]. 3.2 s from t=300 s, errors of the final FIRE vs dominant peak."""
import pickle; from build9 import *
def go(a):
    r,kw,ov,tag=a; t,v,ref=ecgseg(r,300.,3.2); o='?'
    for st in ('0.5m','0.37m'):
        try: o=bench9('%s_%d'%(tag,r),t,v,tmo=1500,step=st,**kw,**ov); break
        except Exception as e: o=str(e)[-300:]
    if isinstance(o,str): return r,None,o
    pickle.dump(o,open(os.path.join(RUN,'%s_%d.pkl'%(tag,r)),'wb')); vr=np.median(o['vref'])
    return r,final_err(o,ref,.3),'fires %d P %.0f pW wall %.0f vref %.3f'%(len(o['fires']),o['pW'],o['wall'],vr)
def batch(recs,kw={},ov={},tag='q9',wk=4):
    E=[]
    for r,e,s in ThreadPoolExecutor(wk).map(go,[(r,kw,ov,tag) for r in recs]):
        print(r,'' if e is None else e.round(2).tolist(),s,flush=True); E+=[] if e is None else [e]
    e=np.concatenate(E); m=np.nanmedian(e); print(tag,kw,ov,'n %d missed %d lag %.2f w1 %.0f%% w1.5 %.0f%% max dev %.1f'%(len(e),np.isnan(e).sum(),m,(abs(e-m)<=1).mean()*100,(abs(e-m)<=1.5).mean()*100,np.nanmax(abs(e-m)))); return e
if __name__=='__main__':
    recs=[int(x) for x in sys.argv[1].split(',')]; kw={};ov={}
    for a in sys.argv[2:]:
        k,x=a.split('='); x=x if k in('corner','step','tag') else float(x); (kw if k in('corner','temp','vdd','iref') else ov)[k]=x
    batch(recs,kw,{k:x for k,x in ov.items() if k!='tag'},ov.get('tag','q9'))
