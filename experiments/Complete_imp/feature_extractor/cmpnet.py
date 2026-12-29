"""the same random DS2 beats through the transistor classifier before (27 Dec) and after (28 Dec) the correction of the netlist: weighted accuracy, agreement, what changed. usage: cmpnet.py"""
import os,numpy as np; os.environ.setdefault('TRIG','first')
from recheck import final
from est import cp
a=np.load('results/all_DS2.npz'); m=np.load('results/smp_DS2.npz'); N=49579; M=len(a['y']); L=.05; NL,NH=M-round(M*L),round(M*L)
acc=((a['I'].argmax(1)==a['y'])&(a['y']>=0)).sum()/N*100; R={}
for S in ('DS2','DS2n'):
    o=final(S); q=np.argsort(o['pos']); o={k:v[q] for k,v in o.items()}; assert len(o['pos'])==286 and (o['id']==m['id']).all(); R[S]=o
    low,lab,w=m['low'],o['lab'],m['w']; md=a['I'][o['id']].argmax(1); d=o['dec']; e=d==md; ok=~np.isnan(o['E'])
    g=((d==lab)*1.-(md==lab))*(lab>=0); est=lambda i:100*(NL*g[i][~low[i]].mean()+NH*g[i][low[i]].mean())/N
    r=np.random.default_rng(1); iL,iH=np.where(~low)[0],np.where(low)[0]; b=[est(np.r_[r.choice(iL,len(iL)),r.choice(iH,len(iH))]) for _ in range(4000)]; e0=est(np.arange(286))
    print(f"{S}: failed {(~ok).sum()}, not one line high {(d<0).sum()} | same as model: ordinary {e[~low].sum()} of {(~low).sum()} (limits {cp(e[~low].sum(),176)[0]:.1f} to {cp(e[~low].sum(),176)[1]:.1f}), close {e[low].sum()} of {low.sum()} (limits {cp(e[low].sum(),110)[0]:.1f} to {cp(e[low].sum(),110)[1]:.1f}), weighted {100*(.95*e[~low].mean()+.05*e[low].mean()):.2f} %")
    print(f"   right among close: transistors {(d==lab)[low].sum()}, model {(md==lab)[low].sum()} | accuracy {acc:.2f} {e0:+.2f} = {acc+e0:.2f} % ({acc+np.percentile(b,2.5):.2f} to {acc+np.percentile(b,97.5):.2f}) | energy {np.average(o['E'][ok],weights=w[ok]):.2f} nJ, max {np.nanmax(o['E']):.2f} | answer {np.nanmean(o['ts']):.3f} us, max {np.nanmax(o['ts']):.3f}")
A,B=R['DS2'],R['DS2n']; c=A['dec']!=B['dec']; print(f"old against new netlist: same decision {(~c).sum()} of 286, ordinary {(~c)[~low].sum()} of 176, close {(~c)[low].sum()} of 110 | changed beats: right before {(A['dec']==lab)[c].sum()}, right now {(B['dec']==lab)[c].sum()}")
mg=lambda o:np.diff(np.sort(o['I'],1)[:,-2:],axis=1)[:,0]*1e6
for i in np.where(c)[0]: print('  beat',A['id'][i],'record',a['rec'][A['id'][i]],'annotated','NSVFQ'[lab[i]],'model','NSVFQ'[md[i]],'before','NSVFQ-'[A['dec'][i]],'now','NSVFQ-'[B['dec'][i]],'margin uA before %.2f now %.2f'%(mg(A)[i],mg(B)[i]))
