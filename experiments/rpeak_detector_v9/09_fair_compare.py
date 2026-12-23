"""Same beats, same reference, same scoring: v8 ngspice (saved tt37 runs), v9 ngspice, v9 model."""
import pickle,glob; from model9_final import *
s=importlib=__import__('importlib').import_module('06_score'); q=tuple(float(F9[k]) for k in CK9); A={'v8 ngspice':{}, 'v9 ngspice':{}, 'v9 model':{}}; M={k:[] for k in A}
for f in sorted(glob.glob(os.path.join(CACHE,'v9_all_*.pkl'))):
    r=int(f[-7:-4]); g=os.path.join(CACHE,'tt37_%d.pkl'%r)
    if not os.path.exists(g): print('no v8 run for',r); continue
    o=pickle.load(open(f,'rb')); b=pickle.load(open(g,'rb')); t,v=o['ecg']; m=sim9((v/P8['G']).astype(np.float32),np.zeros(1),1/1440,q); d=load(r,4); a=d['ann']/FS-300; z=domref(d,4)-300
    for k,(ff,fi) in {'v8 ngspice':(b['fires'],b['fires']),'v9 ngspice':(o['first'],o['fires']),'v9 model':m}.items():
        ix=match(np.asarray(ff,float),a,TOL_S); w=(a>=2-1.4*(len(sys.argv)>1))&(a<4.9); L=[]
        for i in np.where(w)[0]:
            if ix[i]<0: M[k].append((r,round(float(a[i]),2))); continue
            nx=ff[ix[i]+1] if ix[i]+1<len(ff) else 1e9; h=fi[(fi>=ff[ix[i]]-2e-3)&(fi<nx-2e-3)]; L.append(1e3*(h[-1]-z[i]))
        A[k][r]=np.array(L)
for k,E in A.items():
    e=np.concatenate(list(E.values())); m=np.median(e); y=abs(e-m); print('%-11s beats %d missed %s | lag %.2f | within 1 ms %.1f%% <=2.8 %.1f%% P95 %.1f'%(k,len(e),M[k],m,(y<=1).mean()*100,(y<=2.8).mean()*100,np.percentile(y,95)))
