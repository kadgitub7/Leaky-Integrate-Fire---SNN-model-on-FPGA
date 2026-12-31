"""Inventory of the final netlist: every subcircuit with pins, line range, device list, element counts flattened to the top. Writes data/netlist_inventory.json and data/devices.csv. usage: netlist_inventory.py [netlist]"""
import re,json,sys,collections,csv,hashlib,math
F=sys.argv[1] if len(sys.argv)>1 else 'experiments/Complete_imp/feature_extractor/spice/ecg_system_v12.spice'
raw=open(F,encoding='utf8').read(); L=raw.split('\n'); S={}; cur=None
for n,l in enumerate(L,1):
    if l.startswith('.subckt'): t=l.split(); cur=t[1]; S[cur]=dict(pins=[a for a in t[2:] if '=' not in a],par=[a for a in t[2:] if '=' in a],l0=n,dev=[],inst=[],rc=[],beh=[],com=[])
    elif l.startswith('.ends'): S[cur]['l1']=n; cur=None
    elif cur and l[:1] in 'Xx' and l.strip():
        t=l.split(); kv={a.split('=')[0]:a.split('=')[1] for a in t if '=' in a}; q=[a for a in t if '=' not in a]; m=q[-1]
        (S[cur]['dev'] if m.startswith('sky130') else S[cur]['inst']).append(dict(name=q[0],nodes=q[1:-1],model=m,line=n,**kv))
    elif cur and l[:1] in 'CR' and l.strip(): S[cur]['rc'].append(l)
    elif cur and l[:1]=='B': S[cur]['beh'].append(l)
    elif cur and l[:1]=='*': S[cur]['com'].append(l)
def flat(s):      # devices counted with their parallel units; capacitance from 2 fF/um2 is not used here, only drawn area
    c=collections.Counter()
    for d in S[s]['dev']:
        k=d['model'].replace('sky130_fd_pr__',''); m=int(d.get('mult',1)); c[k]+=1; c[k+'|units']+=m
        if 'cap_mim' in k:
            v=[d['w'],d['l']]
            if '{' not in v[0]: c['cap_area_um2']+=float(v[0].rstrip('u'))*float(v[1].rstrip('u'))*m
    c['ReRAM cell']+=len(S[s]['beh'])
    for i in S[s]['inst']:
        f=flat(i['model'])
        for k,v in f.items(): c[k]+=v
        if i['model']=='fdly': c['cap_area_um2']+=500*float(i.get('cf',1))
    return c
used=collections.Counter()
def walk(s,m=1):
    for i in S[s]['inst']: used[i['model']]+=m; walk(i['model'],m)
top=[k for k in S if k=='ecg_system'][0]; walk(top)
O=dict(file=F,sha256=hashlib.sha256(open(F,'rb').read()).hexdigest(),lines=len(L),top=top,total=flat(top),subckts={k:dict(pins=v['pins'],lines=[v['l0'],v['l1']],devices=len(v['dev']),instances=dict(collections.Counter(i['model'] for i in v['inst'])),used=used[k],flat=flat(k),plain_rc=len(v['rc']),behavioural=v['beh']) for k,v in S.items()})
json.dump(O,open('engineering_reference/data/netlist_inventory.json','w'),indent=1)
with open('engineering_reference/data/devices.csv','w',newline='',encoding='utf8') as f:
    w=csv.writer(f); w.writerow('subcircuit line instance model nodes W L mult'.split())
    for k,v in S.items():
        for d in v['dev']: w.writerow([k,d['line'],d['name'],d['model'],' '.join(d['nodes']),d.get('w',''),d.get('l',''),d.get('mult','1')])
print(O['sha256'][:12],len(L)); print({k:round(v) for k,v in O['total'].items()})
for k,v in O['subckts'].items(): print(f"{k:20s} x{v['used']:<4d} lines {v['lines']} own {v['devices']:4d} flat MOS {sum(b for a,b in v['flat'].items() if 'fet' in a and '|' not in a):5d} caps {v['flat'].get('cap_mim_m3_1',0):4d} area {v['flat'].get('cap_area_um2',0):9.0f} um2 cells {v['flat']['ReRAM cell']}")
