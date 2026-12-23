"""Corner runs against nominal on identical beats (six hard records, first 3.2 s)."""
import importlib; s=importlib.import_module('06_score'); from model9 import *
import pickle
def errs(tag):
    o={}
    for r in (100,113,203,207,208,210):
        f=os.path.join(CACHE,'v9_%s_%d.pkl'%(tag,r))
        if not os.path.exists(f): continue
        p=pickle.load(open(f,'rb')); d=load(r,4); a=d['ann']/FS-300; z=domref(d,4)-300; ff,fi=p['first'],p['fires']; m=match(ff,a,TOL_S)
        for i in np.where((a>=.6)&(a<3.1))[0]:
            if m[i]<0: o[r,round(float(a[i]),2)]=np.nan; continue
            nx=ff[m[i]+1] if m[i]+1<len(ff) else 1e9; g=fi[(fi>=ff[m[i]]-2e-3)&(fi<nx-2e-3)]; o[r,round(float(a[i]),2)]=1e3*(g[-1]-z[i])
    return o
N=errs('all'); L=2.13
for tag in ('all','vlo','vhi','ss','ff','t25','t45','ilo','ihi'):
    E=errs(tag); k=[x for x in E if x in N]; 
    if not k: continue
    e=np.array([E[x] for x in k]); n=np.array([N[x] for x in k]); m=np.nanmedian(e); print('%-4s records %d beats %d | missed %d (nominal %d) | lag %.2f | within 1 ms of nominal lag: %.0f%%, own lag %.0f%% (nominal same beats %.0f%%) | shift vs nominal, median %.2f ms'%(tag,len({x[0] for x in k}),len(k),np.isnan(e).sum(),np.isnan(n).sum(),m,np.nanmean(abs(e-L)<=1)*100,np.nanmean(abs(e-m)<=1)*100,np.nanmean(abs(n-L)<=1)*100,np.nanmedian(e-n)))
    if tag in ('vlo','ss') or '-v' in sys.argv: print('    ',[(x[0],x[1],round(float(n_),1),round(float(e_),1)) for x,n_,e_ in zip(k,n,e) if abs(e_-n_)>.7])
