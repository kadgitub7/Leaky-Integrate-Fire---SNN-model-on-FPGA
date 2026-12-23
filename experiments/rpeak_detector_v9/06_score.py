"""Score the validation runs: detection on the first FIRE of each beat, timing on the last FIRE against the dominant peak."""
import pickle,glob; from model9 import *
def sc(tag,tmin=.6):
    E={};T=np.zeros(3,int);P=[];X=[]
    for f in sorted(glob.glob(os.path.join(CACHE,'v9_%s_*.pkl'%tag))):
        o=pickle.load(open(f,'rb')); r=int(f[-7:-4]); d=load(r,4); a=d['ann']/FS-o['t0']; z=domref(d,4)-o['t0']; ff=o['first']; fi=o['fires']
        m=match(ff,a,TOL_S); w=(a>=tmin)&(a<o['T']-.1); used=set(m[m>=0]); fp=[k for k,x in enumerate(ff) if k not in used and tmin<=x<o['T']-.1]
        T+=[(w&(m>=0)).sum(),(w&(m<0)).sum(),len(fp)]; P.append(o['pW']); L=[]
        for i in np.where(w&(m>=0))[0]:
            nx=ff[m[i]+1] if m[i]+1<len(ff) else 1e9; g=fi[(fi>=ff[m[i]]-2e-3)&(fi<nx-2e-3)]; L.append(1e3*(g[-1]-z[i]))
        E[r]=np.array(L)
        if fp or (w&(m<0)).any(): X.append((r,'FP',ff[fp].round(2).tolist(),'FN',a[w&(m<0)].round(2).tolist()))
    return E,T,P,X
if __name__=='__main__':
    L0=None
    for tag in (sys.argv[1:] or ['all','vlo','vhi','ss','ff','t25','t45','ilo','ihi']):
        E,T,P,X=sc(tag)
        if not E: continue
        e=np.concatenate(list(E.values())); m=np.median(e); L0=m if tag=='all' else L0; z=abs(e-m)
        print('%-4s rec %d TP/FN/FP %s | lag %.2f | within 1 ms: own lag %.1f%%, nominal lag %.1f%% | <=2.8 %.1f%% P95 %.2f | P %.0f pW'%(tag,len(E),T.tolist(),m,(z<=1).mean()*100,(abs(e-(L0 or m))<=1).mean()*100,(z<=2.8).mean()*100,np.percentile(z,95),np.mean(P)),X)
        if tag=='all': print('   records with beats >1 ms off:',{r:(x-m).round(1)[abs(x-m)>1].tolist() for r,x in E.items() if (abs(x-m)>1).any()})
