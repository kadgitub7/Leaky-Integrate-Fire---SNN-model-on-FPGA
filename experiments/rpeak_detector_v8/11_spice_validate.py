"""Transistor-level validation on real ECG. usage: tag secs workers [corner temp vdd] -- recs...   (writes results/<tag>.json)
Each record: one segment starting at SEG0 (chosen before looking at results: t=300 s; first 2 s ignored as settling)."""
import sys,json,pickle; from spice_tools import *; from rescore import strict
tag,secs,wk=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]); i=sys.argv.index('--'); ex_=sys.argv[4:i]; recs=[int(r) for r in sys.argv[i+1:]] or ALL
corner,temp,vdd=(ex_+['tt','37','.9'][len(ex_):]); SEG0=300.
P=json.load(open(os.path.join(HERE,'design_params.json'))); S_=sizing(P); OUTD=os.path.join(HERE,'results'); os.makedirs(OUTD,exist_ok=True)
OPT=json.loads(os.environ.get('RPK_SIM','{}'))   # solver-only options (step, cs, band, tmo) for records that stall
D=with_ref([load(r,1) for r in recs],1); J=os.path.join(OUTD,tag+'.json'); res={}
def go(d):
    t,v=seg(d,SEG0,secs,P['G'],1); o=bench('%s_%d'%(tag,d['rec']),t,v,S_,corner=corner,temp=float(temp),vdd=float(vdd))
    if o['t'][-1]<.995*secs and OPT: raise RuntimeError('INCOMPLETE with '+str(OPT))
    if o['t'][-1]<.995*secs:   # solver stalled: retry tighter, never score a partial run
        o=bench('%s_%d'%(tag,d['rec']),t,v,S_,corner=corner,temp=float(temp),vdd=float(vdd),step='0.7m',cs=3e-15)
        if o['t'][-1]<.995*secs: raise RuntimeError('INCOMPLETE rec %d stopped at %.2f s'%(d['rec'],o['t'][-1]))
    a=d['ann']/FS; m=(a>=SEG0+2)&(a<SEG0+secs-.1); A=a[m]-SEG0; ref=d['ref'][m]-SEG0; f=o['fires']; f=f[(f>=2-TOL_S)&(f<secs-.1+TOL_S)]
    ix=match(f,A,TOL_S); ok=ix>=0; un=[x for k,x in enumerate(f) if k not in set(ix[ok]) and 2<=x<secs-.1 and np.min(np.abs(a-SEG0-x))>TOL_S]; e=(f[ix[ok]]-ref[ok])*1e3
    # behavioural model on the identical input
    b=sim((v/P['G']).astype(np.float32),1/FS,tuple(float(P[k]) for k in CK),NO)[0]; b=b[(b>=2-TOL_S)&(b<secs-.1+TOL_S)]; ib=match(b,A,TOL_S)
    q=o['t']>1; pw=-np.trapezoid(o['idd'][q],o['t'][q])/(o['t'][-1]-o['t'][q][0])*float(vdd)
    r=dict(TP=int(ok.sum()),FN=int((~ok).sum()),FP=len(un),err=[round(float(x),2) for x in e],miss=[round(float(x),2) for x in A[~ok]],extra=[round(float(x),2) for x in un],bTP=int((ib>=0).sum()),bFP=len([x for k,x in enumerate(b) if k not in set(ib[ib>=0]) and 2<=x<secs-.1 and np.min(np.abs(a-SEG0-x))>TOL_S]),pW=pw*1e12,wall=round(o['wall']))
    pickle.dump({k:o[k].astype(np.float32) for k in OUT+['t']}|{'ecg_t':t,'ecg':v,'ref':ref,'fires':f},open(os.path.join(CACHE,'%s_%d.pkl'%(tag,d['rec'])),'wb'))
    r['TP'],r['FN'],fp,W=strict(tag,d['rec']); r.update(FP=len(fp),extra=[round(x,2) for x in fp],refr_ms=[round(min(W)),round(max(W))])   # strict: double fires count
    return d['rec'],r
with ThreadPoolExecutor(wk) as ex:
    from concurrent.futures import as_completed
    for fu in as_completed([ex.submit(go,d) for d in D]):
        try: k,r=fu.result()
        except Exception as e_: print('FAILED',str(e_)[-300:],flush=True); continue
        res[k]=r; json.dump(res,open(J,'w'),indent=0)
        print(k,'TP %d FN %d FP %d (behav TP %d FP %d)'%(r['TP'],r['FN'],r['FP'],r['bTP'],r['bFP']),'med err %.2f'%np.median(r['err'] or [np.nan]),'P=%.0f pW wall %d'%(r['pW'],r['wall']),r['miss'],r['extra'],'refr',r['refr_ms'],flush=True)
if not res: sys.exit('no record completed')
t=np.array([[r['TP'],r['FN'],r['FP']] for r in res.values()]).sum(0); e=np.concatenate([r['err'] for r in res.values()]); own_=np.concatenate([np.abs(np.array(r['err'])-np.median(r['err'])) for r in res.values() if r['err']])
print('TOTAL',len(res),'records',t,'Se %.2f PPV %.2f'%summary(*t),'| latency med %.2f, |e|<=2.8 after own-median %.1f%%'%(np.median(e),(own_<=2.8).mean()*100),'| mean power %.0f pW'%np.mean([r['pW'] for r in res.values()]))
