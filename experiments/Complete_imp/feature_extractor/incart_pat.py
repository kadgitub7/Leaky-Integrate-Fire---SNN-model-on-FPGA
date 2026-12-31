"""INCART result per patient (75 recordings, 32 patients): interval by drawing patients, patient table"""
import re,numpy as np
G,p={},None
for l in open('C:/Users/kadhi/ecg_data/incartdb_1.0.0/files-patients-diagnoses.txt',encoding='utf8',errors='replace'):
    m=re.match(r'\s*patient\s+(\d+)',l,re.I)
    if m: p=int(m[1]); continue
    if p and re.match(r'\s*I\d\d',l): [G.setdefault(int(x),p) for x in re.findall(r'I(\d\d)',l)]
z=np.load('results/incart_incart.npz'); P=np.r_[z['I'].argmax(1),np.full(len(z['M']),9)]; Y=np.r_[z['y'],z['M']]; R=np.r_[z['rec'],z['Mrec']].astype(int)-9000; assert sorted(G)==list(range(1,76)),(len(G),set(range(1,76))-set(G))
pt=np.array([G[r] for r in R]); u=np.unique(pt); h={k:((P==Y)[pt==k].sum(),(pt==k).sum()) for k in u}; q=np.random.default_rng(0); b=[(lambda s:sum(h[k][0] for k in s)/sum(h[k][1] for k in s))(q.choice(u,len(u))) for _ in range(5000)]; a=np.array([100*x/y for x,y in h.values()])
print(len(u),'patients, accuracy %.2f, 95 %% interval by drawing patients %.1f to %.1f, median patient %.2f'%(100*(P==Y).mean(),*np.percentile(b,[2.5,97.5]).__mul__(100),np.median(a)))
for c in(1,2): v=[(k,((Y==c)&(pt==k)).sum(),100*(P[(Y==c)&(pt==k)]==c).mean()) for k in u if ((Y==c)&(pt==k)).sum()>=20]; r=np.array([x[2] for x in v]); print('NSV'[c],'recall per patient with 20 or more such beats:',len(v),'patients, median %.1f, below 50 %%: %d'%(np.median(r),(r<50).sum()),'largest groups',[(int(k),int(n),round(float(w),1)) for k,n,w in sorted(v,key=lambda t:-t[1])[:5]])
print('patients below 90 %:',[(int(k),round(float(x),1)) for k,x in zip(u,a) if x<90])
