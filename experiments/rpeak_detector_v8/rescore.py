"""Strict rescoring of saved transistor runs: every pulse is either one beat's match or a false alarm.
Matching uses all labels, including those outside the window, so only true window-edge beats are exempt."""
import sys,glob,pickle,json,re; from ckt import *
def strict(tag,rec,SEG0=300.,start=2.):
    o=pickle.load(open(os.path.join(CACHE,'%s_%d.pkl'%(tag,rec)),'rb')); d=load(rec,1); end=float(o['ecg_t'][-1])-.1; A=d['ann']/FS-SEG0; q=o['refr'];t=o['t']; vd=.9 if q.max()<.93 and q.max()>.85 else float(q.max())
    i=np.where((q[:-1]<vd/2)&(q[1:]>=vd/2))[0]; f=np.sort(np.unique(np.r_[o['fires'],t[i]+(vd/2-q[i])/(q[i+1]-q[i])*(t[i+1]-t[i])].round(4))); f=f[np.r_[True,np.diff(f)>.0015]]
    A=A[(A>0)&(A<end+.5)]; m=match(f,A,TOL_S); used=set(m[m>=0]); w=(A>=start)&(A<end); fp=[float(x) for k,x in enumerate(f) if k not in used and start<=x<end]
    dn=np.where((q[:-1]>=vd/2)&(q[1:]<vd/2))[0]; W=[float(t[dn[dn>k][0]]-t[k])*1e3 for k in i if (dn>k).any()]
    return int((w&(m>=0)).sum()),int((w&(m<0)).sum()),fp,W
if __name__=='__main__':
    for tag in sys.argv[1:]:
        T=np.zeros(3,int); X=[]; W=[]
        for p in sorted(glob.glob(os.path.join(CACHE,tag+'_[12][0-9][0-9].pkl'))):
            r=int(p[-7:-4]); a,b,fp,w=strict(tag,r); T+=[a,b,len(fp)]; W+=w
            if fp: X.append((r,[round(x,3) for x in fp]))
        print(tag,'TP FN FP',T,'Se %.2f PPV %.2f'%summary(*T),'| refractory ms: median %.0f, <150 ms: %d of %d'%(np.median(W),sum(x<150 for x in W),len(W)),'| extras',X)
