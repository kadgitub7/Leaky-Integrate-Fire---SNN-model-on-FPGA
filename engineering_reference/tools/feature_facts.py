"""Numbers for the feature chapters: class statistics of every feature on DS1 and DS2 (circuit model, typical chip), correlation with the Python reference, importance by shuffling with the frozen classifier. Run in feature_extractor/. Nothing is trained or chosen here. Writes data/feature_facts.json and data/feature_scatter.npz"""
import os,sys,json; os.environ.setdefault('TRIG','n11_first'); sys.path.insert(0,'.'); sys.argv=['x']
from train import *; from clsys import iface; import ftwin; from scipy.stats import spearmanr; from sklearn.metrics import roc_auc_score
R='../../../engineering_reference/data'; NM=['F1','F4','F2','F5','F6','F3','F7','F8']; c,h=iface(); z=np.load('results/weights.npz'); n=Chip(0); n.w1.data=torch.tensor(z['w1']); n.w2.data=torch.tensor(z['w2']); O={}
for S in ('DS1','DS2'):
    X,y,r=feat(getattr(g,S)); P,PH=[a[b>=0] for a,b,_ in (ftwin.dataset(getattr(g,S),fhp=0),ftwin.dataset(getattr(g,S)))]; assert len(P)==len(X); o={}; base=stats(predict(n,prep(X,c,h)),y); rg=np.random.default_rng(0)
    for i,m in enumerate(NM):
        x=X[:,i]*1e3; e={'class':{k:dict(n=int((y==j).sum()),mean=float(x[y==j].mean()),sd=float(x[y==j].std()),q=np.percentile(x[y==j],[2.5,25,50,75,97.5]).round(2).tolist()) for j,k in enumerate('NSVF')}}
        s=-1 if m=='F7' else 1; a=lambda W:abs(W[:,i]) if m=='F4' else W[:,i]*s; xx=abs(x) if m=='F4' else x
        e['rho_raw']=float(spearmanr(xx,a(P))[0]); e['rho_hp']=float(spearmanr(xx,a(PH))[0]); e['range']=np.percentile(x,[.5,99.5]).round(1).tolist(); e['beyond']=float((abs(X[:,i]-c[i])>h[i]).mean()*100)
        for j,k in ((1,'S'),(2,'V'),(3,'F')): u,v=xx[y==0],xx[y==j]; e['d_'+k]=float(abs(u.mean()-v.mean())/np.sqrt((u.var()+v.var())/2)); q=roc_auc_score((y[(y==0)|(y==j)]==j),xx[(y==0)|(y==j)]); e['auc_'+k]=float(max(q,1-q))
        t=[]
        for _ in range(3): Y=X.copy(); Y[:,i]=X[rg.permutation(len(X)),i]; t.append(stats(predict(n,prep(Y,c,h)),y)-base)
        e['shuffle']=np.mean(t,0).round(2).tolist(); o[m]=e; print(S,m,{k:(v if not isinstance(v,float) else round(v,3)) for k,v in e.items() if k!='class'},flush=True)
    o['base']=base.round(2).tolist(); C=np.corrcoef(X.T); o['corr']=C.round(3).tolist(); O[S]=o; k=np.random.default_rng(1).permutation(len(X))[:12000]; np.savez(f'{R}/feature_scatter_{S}.npz',X=X[k]*1e3,P=P[k],PH=PH[k],y=y[k])
json.dump(O,open(f'{R}/feature_facts.json','w'),indent=1)
gp,gn,g2=z['gp'],z['gn'],z['g2']; json.dump(dict(formed_w1=int((gp>5e-7).sum()+(gn>5e-7).sum()),formed_w2=int((g2>5e-7).sum()),cells=int(gp.size+gn.size+g2.size),gmean_w1=float(np.maximum(gp,gn)[np.maximum(gp,gn)>5e-7].mean()*1e6),gmean_w2=float(g2[g2>5e-7].mean()*1e6),center=(c*1e3).round(2).tolist(),half=(h*1e3).round(2).tolist()),open(f'{R}/weights_facts.json','w'),indent=1); print(open(f'{R}/weights_facts.json').read())
