"""Final behavioural result: every beat of all 44 records, 720 Hz grid, nominal design. Writes results/full_dataset.json"""
import json; from ckt import *
P=json.load(open(os.path.join(HERE,'design_params.json'))); UP=2; D=with_ref(load_all(UP),UP); ex=ThreadPoolExecutor(2)
R=list(ex.map(lambda d:evc(d,P,UP),D)); t=np.sum([r[:3] for r in R],0); print(rep(R,'ALL'),own(R)); print('TP FN FP',t)
for n,S in (('DS1',DS1),('DS2',DS2)): print(rep([r for d,r in zip(D,R) if d['rec'] in S],n))
vf=0
for d in D:
    if len(d['vf']):
        f=sim(d['x'][prim(d)],1/(FS*UP),tuple(float(P[k]) for k in CK),NO)[0]; vf+=sum(((f>a)&(f<b)).sum() for a,b in d['vf'])
print('fires inside ventricular-flutter episodes (record 207, no beats annotated):',vf,'-> PPV without them %.2f'%(100*t[0]/(t[0]+t[2]-vf)))
notch=[108,111,117,118]; q=[r for d,r in zip(D,R) if d['rec'] not in notch]; print(rep(q,'40 records without split-QRS 108/111/117/118'))
e=np.concatenate([r[3] for r in R]);m=np.median(e); print('error histogram about lag [ms]',dict(zip(['<-40','-40..-15','-15..-2.8','+-2.8','2.8..15','>15'],np.histogram(e-m,[-999,-40,-15,-2.8,2.8,15,999])[0].tolist())), 'within 1 ms: %.1f%%'%((abs(e-m)<=1).mean()*100))
tab=[(d['rec'],int(r[0]),int(r[1]),int(r[2]),round(float(np.median(r[3])),2),round(float((abs(r[3]-np.median(r[3]))<=2.8).mean()*100),1)) for d,r in zip(D,R)]
os.makedirs('results',exist_ok=True); json.dump([dict(zip(('rec','TP','FN','FP','lag_ms','within2p8_pct'),x)) for x in tab],open('results/full_dataset.json','w'))
print('records with Se<99 or PPV<99:',[(a,'Se %.1f PPV %.1f'%summary(b,c,f)) for a,b,c,f,_,_ in tab if min(summary(b,c,f))<99])
