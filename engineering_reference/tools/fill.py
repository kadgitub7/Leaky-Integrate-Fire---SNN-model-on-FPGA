"""Replace {{...}} in src/*.md by generated tables and by texts of data/fill.json; writes build/*.md"""
import json,glob,os,re,sys; H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); f=json.load(open(f'{H}/data/feature_facts.json')); T=json.load(open(f'{H}/data/fill.json',encoding='utf-8')) if os.path.exists(f'{H}/data/fill.json') else {}
u=lambda v,n=1:(f'{v:.{n}f}').replace('-','−')
def feat(n):
    o=[f'Table: {n}, voltage relative to vcm by class, DS2 (DS1 mean in the last column), mV','| Class | Beats | Mean | SD | Middle half | 95 % of beats | d to N | AUC | DS1 mean |','|---|--:|--:|--:|---|---|--:|--:|--:|']; d,e=f['DS2'][n],f['DS1'][n]
    for c in 'NSVF': q=d['class'][c]; Q=q['q']; o.append(f"| {c} | {q['n']:,} | {u(q['mean'])} | {u(q['sd'])} | {u(Q[1])} to {u(Q[3])} | {u(Q[0])} to {u(Q[4])} | "+('– | –' if c=='N' else f"{u(d['d_'+c],2)} | {u(d['auc_'+c],2)}")+f" | {u(e['class'][c]['mean'])} |")
    o.append(''); o.append(f"*{u(d['beyond'],1)} % of the DS2 beats lie beyond the input range and are clipped ({u(e['beyond'],1)} % on DS1).*"); return '\n'.join(o)
os.makedirs(f'{H}/build',exist_ok=True); miss=set()
def rep(m):
    k=m[1]
    if k.startswith('T:'): return feat(k[2:])
    if k.startswith('A:'): sys.path.insert(0,f'{H}/tools'); import tables as t; return {'INV':t.inventory,'WL':t.sizes,'CAP':t.caps,'REC':t.records,'SCR':t.scripts,'REF':lambda:open(f'{H}/data/references.md',encoding='utf-8').read()}[k[2:]]()
    if k in T: return T[k]
    miss.add(k); return ''
for p in sorted(glob.glob(f'{H}/src/*.md')): s=open(p,encoding='utf-8').read(); s=re.sub(r'\{\{(.+?)\}\}',rep,s); open(f'{H}/build/{os.path.basename(p)}','w',encoding='utf-8').write(s)
print('open placeholders:',miss)
