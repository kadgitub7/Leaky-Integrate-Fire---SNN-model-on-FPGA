"""Facts about the MIT-BIH files used: header data and annotation counts per record. Writes data/dataset_facts.json. No signal processing."""
import wfdb,glob,os,json,collections
D='experiments/../mitdb_data' if os.path.isdir('mitdb_data') else 'mitdb_data'
AAMI={**{c:'N' for c in 'NLRej'},**{c:'S' for c in 'AaJS'},**{c:'V' for c in 'VE'},'F':'F','/':'Q','f':'Q','Q':'Q'}
DS1='101 106 108 109 112 114 115 116 118 119 122 124 201 203 205 207 208 209 215 220 223 230'.split()
DS2='100 103 105 111 113 117 121 123 200 202 210 212 213 214 219 221 222 228 231 232 233 234'.split()
out={}
for f in sorted(glob.glob(f'{D}/*.hea')):
    k=os.path.basename(f)[:-4]
    if not k.isdigit(): continue
    h=wfdb.rdheader(f'{D}/{k}'); a=wfdb.rdann(f'{D}/{k}','atr'); c=collections.Counter(a.symbol); aa=collections.Counter(AAMI[s] for s in a.symbol if s in AAMI); early=sum(1 for s,t in zip(a.symbol,a.sample) if s in AAMI and t<3*360)
    out[k]=dict(set='DS1' if k in DS1 else 'DS2' if k in DS2 else 'none',fs=h.fs,sig_len=h.sig_len,leads=h.sig_name,gain=h.adc_gain,adc_bits=h.adc_res,comments=h.comments[:1],symbols=dict(c),aami=dict(aa),first3s=early)
json.dump(out,open('engineering_reference/data/dataset_facts.json','w'),indent=1)
for s in ('DS1','DS2'):
    t=collections.Counter(); sy=collections.Counter(); 
    for k in out:
        if out[k]['set']==s: t.update(out[k]['aami']); sy.update({a:b for a,b in out[k]['symbols'].items() if a in AAMI})
    print(s,sum(1 for k in out if out[k]['set']==s),'records',dict(t),sum(t.values()),dict(sy),'first 3 s',sum(o['first3s'] for o in out.values() if o['set']==s))
print('none',[k for k in out if out[k]['set']=='none'],'records on disk',len(out)); print({k:o['leads'] for k,o in out.items() if o['leads']!=['MLII','V1']}); print(set((o['fs'],o['sig_len'],tuple(o['gain']),tuple(o['adc_bits'])) for o in out.values()))
for k,o in out.items(): print(k,o['set'],o['leads'],o['comments'],o['aami'])
