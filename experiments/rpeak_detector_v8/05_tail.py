from full import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
P={'fl': 8.0, 'fh': 0.9352, 'a': 0.0938, 'ts': 0.0046, 'k': 0.6196, 'floor': 0.1049, 'ta': 0.0254, 'td': 2.2082, 'refr': 0.18, 'g': 2.4778, 'tg': 0.1518, 'ff': 83.1613, 'fhf': 1.0707, 'h': 0.0062, 'amin': 0.1051}
up=2; D=with_ref(load_all(up),up); E=[];sel=[]
print('rec  n  early<-4 late>4 | med early, med late | gate-ref median of early | sym mix of tail')
from collections import Counter
for d in D:
    f,g=detect(d['x'][prim(d)],1/(FS*up),tuple(P[k] for k in KEYS),0); r=score(f,d); a=d['ann']/FS;s=a>=SETTLE_S;ok=r[4]>=0;q=f>=SETTLE_S;ix=r[4][ok]
    e=(f[q][ix]-d['ref'][s][ok])*1e3-2.63; gg=(g[q][ix]-d['ref'][s][ok])*1e3; sy=d['sym'][s][ok]
    E.append(e); bad=abs(e)>4
    if bad.mean()>.02: print(d['rec'],len(e),'%5.1f%% %5.1f%% | %6.1f %6.1f | %6.1f |'%((e<-4).mean()*100,(e>4).mean()*100,np.median(e[e<-4]) if (e<-4).any() else 0,np.median(e[e>4]) if (e>4).any() else 0,np.median(gg[e<-4]) if (e<-4).any() else 0),dict(Counter(map(str,sy[bad])).most_common(3)),'of',dict(Counter(map(str,sy)).most_common(3)))
    if bad.mean()>.02 and len(sel)<12:
        j=np.where(bad)[0]; sel.append((d,d['ref'][s][ok][j[len(j)//2]],f[q][ix][j[len(j)//2]],a[s][ok][j[len(j)//2]],gg[j[len(j)//2]]))
e=np.concatenate(E); print('tail total %.2f%%: early %.2f late %.2f; hist'%((abs(e)>4).mean()*100,(e<-4).mean()*100,(e>4).mean()*100)); print(np.histogram(e,[-200,-60,-40,-25,-15,-8,-4,4,8,15,25,40,60,200]))
fig,ax=plt.subplots(3,4,figsize=(17,9))
for A,(d,rf,ff,an,gg) in zip(ax.flat,sel):
    x=d['x'][prim(d)];c=int(rf*FS*up);w=np.arange(-150,200);A.plot(w/(FS*up)*1e3,x[c+w]);A.axvline(0,c='g',label='ref');A.axvline((ff-rf)*1e3,c='r',label='fire');A.axvline((an-rf)*1e3,c='k',ls=':',label='label');A.axvline(gg,c='orange',label='gate');A.set_title(d['rec'])
ax[0,0].legend(); plt.tight_layout(); plt.savefig(os.path.join(CACHE,'tail.png'),dpi=60); print(CACHE)
