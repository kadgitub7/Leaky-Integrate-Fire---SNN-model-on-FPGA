"""Two runs (108 nominal, 210 at 25 C) stop at one instant in ngspice whatever the step/tolerance. A run restarted
at 5 s passes that instant. Score = run A (0 .. just before the stall) + run B (from 5 s), joined at CUT; the fires
of both runs in the overlap must agree or this script fails."""
import json,pickle; from spice_tools import *; from rescore import strict
S_=sizing(json.load(open(os.path.join(HERE,'design_params.json')))); B0=5.
def one(a):
    r,secs,temp,tag,stop,cut=a; d=with_ref([load(r,1)],1)[0]; t,v=seg(d,300.,secs,100,1); m=t>=B0-1e-9
    with ThreadPoolExecutor(2) as ex:
        fa=ex.submit(bench,'%s_%dA'%(tag,r),t,v,S_,temp=temp,tran=stop); fb=ex.submit(bench,'%s_%dB'%(tag,r),t[m]-t[m][0],v[m],S_,temp=temp); A,B=fa.result(),fb.result()
    off=t[m][0]; B['t']=B['t']+off; B['fires']=B['fires']+off; assert B['t'][-1]>.995*secs
    oa=A['fires'][(A['fires']>B0+1)&(A['fires']<cut)]; ob=B['fires'][(B['fires']>B0+1)&(B['fires']<cut)]; assert len(oa)==len(ob) and len(oa)>0,(oa,ob)
    ia,ib=A['t']<cut,B['t']>=cut; o={k:np.r_[A[k][ia],B[k][ib]].astype(np.float32) for k in OUT+['t']}; o['fires']=np.r_[A['fires'][A['fires']<cut],B['fires'][B['fires']>=cut]]
    a_=d['ann']/FS; q=(a_>=302)&(a_<300+secs-.1); o.update(ecg_t=t,ecg=v,ref=d['ref'][q]-300); pickle.dump(o,open(os.path.join(CACHE,'%s_%d.pkl'%(tag,r)),'wb'))
    TP,FN,fp,W=strict(tag,r); f=o['fires']; ix=match(f,a_[q]-300,TOL_S); ok=ix>=0; err=(f[ix[ok]]-o['ref'][ok])*1e3
    return 'rec %d %s: TP %d FN %d FP %d | overlap %d fires agree within %.3f ms | refractory %.0f-%.0f ms | median error %.2f ms, |e|<=2.8 after own-median %.0f%% | missed %s'%(r,tag,TP,FN,len(fp),len(oa),abs(oa-ob).max()*1e3,min(W),max(W),np.median(err),(abs(err-np.median(err))<=2.8).mean()*100,(a_[q]-300)[~ok].round(2))
if __name__=='__main__':
    for x in ThreadPoolExecutor(2).map(one,[(108,14.,37.,'tt37',8.7302,8.65),(210,11.,25.,'corner_tt25',8.5731,8.5)]): print(x,flush=True)
