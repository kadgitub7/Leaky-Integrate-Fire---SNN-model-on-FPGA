"""Deliverables B to F and the spreadsheets, from build/*.md, data/*.md and src_b/. usage: make_rest.py [B C D E F X] ; needs fill.py first"""
import sys,os,re,subprocess,glob; H=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); os.chdir(H); sys.path.insert(0,'tools'); import tables as t, xlsx
R=lambda p:open(p,encoding='utf-8').read()
def tab(p): return [[c.strip() for c in l.strip().strip('|').split(' | ')] for l in R(p).strip().split('\n')]
def md(rows,cap): return f'Table: {cap}\n'+'\n'.join('| '+' | '.join(r)+' |' if i!=1 else '|'+'---|'*len(rows[0])+'\n| '+' | '.join(r)+' |' for i,r in enumerate(rows))
def chap(f,*n):       # chapters n of a part
    s=R(f'build/{f}'); o=[]
    for k in n: m=re.search(rf'(?ms)^## Chapter {k}\. .*?(?=^## |\Z)',s); o.append(m[0].strip())
    return '\n\n'.join(o)
def grab(f,cap): return re.search(rf'(?m)^Table: {re.escape(cap)}.*\n(?:\|.*\n?)+',R(f'build/{f}'))[0]
NOTE='> Section numbers without a file name refer to Deliverable A, the Master Engineering Reference. Path names such as `FX/` and `RES/` are explained in its first pages: `FX/` = `experiments/Complete_imp/feature_extractor/`, `RES/` = `FX/results/`, `CL/` = `classifier_v2/`, `LAY/` = `layout/`, `DET/` = `experiments/rpeak_detector_v9/`, `NET` = `FX/spice/ecg_system.spice`, `REF/` = `engineering_reference/`. All results are simulations.\n\n'
def build(name,title,sub,s):
    p=f'build/{name}.md'; open(p,'w',encoding='utf-8').write(s); r=subprocess.run([sys.executable,'tools/build.py',f'{name}.docx',title,sub,p],capture_output=True,text=True,encoding='utf-8',env={**os.environ,'PYTHONUTF8':'1'}); print(name,r.stdout.strip()[-700:],r.stderr[-300:],flush=True)
def B(): build('B_System_Architecture','System Architecture Reference','Analog ECG classification system|Deliverable B. State: 28 December 2026.',re.sub(r'\{\{X:(\w+)\}\}',lambda m:{'TRUTH':lambda:md(tab('data/truth.md'),'Subsystems'),'IFACE':lambda:grab('01_part1.md','Signals between the blocks'),'FEATURES':lambda:grab('03_part3.md','The eight features at a glance')}[m[1]](),R('src_b/B.md').replace('# System architecture\n',f'# System architecture\n\n{NOTE}',1)))
def C():
    s=f'# Circuit and netlist inventory\n\n{NOTE}The searchable tables with every device, node and size are in `C_netlist_inventory.xlsx`.\n\n## 1. All subcircuits\n\n{t.inventory()}\n\n'
    j=t.J('netlist_inventory.json')['subckts']; CARD=tab('data/cards.md')[1:]; s+='## 2. Circuit cards\n\nEvery card gives location, pins, parts, equation and test. Drawings and explanations are in Deliverable A.\n\n'
    for n,eq,test,sec in CARD:
        d=j[n]; f=d['flat']; mos=sum(v for k,v in f.items() if 'fet' in k and 'units' not in k); par=[f"{k} ({v['instances'][n]})" for k,v in j.items() if n in v['instances']]; s+=f"### {n}: {t.DESC[n]}\n\nTable: `{n}`\n| Item | Value |\n|---|---|\n| Netlist | `NET`, lines {d['lines'][0]}–{d['lines'][1]} |\n| Used by | {', '.join(par) or 'top level'} |\n| Pins | `{' '.join(d['pins'][:32])}`{' …' if len(d['pins'])>32 else ''} |\n| Contains | {', '.join(f'{k} ({v})' for k,v in d['instances'].items()) or 'devices only'} |\n| Devices, all levels | {mos:,} transistors, {f.get('cap_mim_m3_1',0)} MIM capacitors ({f.get('cap_area_um2',0):,.0f} µm²), {f.get('res_xhigh_po_0p69',0)} poly resistors, {f.get('ReRAM cell',0):,} ReRAM |\n| Equation | {eq} |\n| Tests | {test} |\n| Explained in | {sec} |\n\n"
    s+=f'## 3. Transistor sizes\n\n{t.sizes(tuple(x for x in dict.fromkeys(r["subcircuit"] for r in t.dev()) if x not in ("cell","rram") and any(r["subcircuit"]==x and "fet" in r["model"] for r in t.dev())))}\n\n## 4. Capacitors\n\n{t.caps()}\n'
    build('C_Circuit_and_Netlist','Circuit and Netlist Reference','Analog ECG classification system|Deliverable C. State: 28 December 2026.',s)
def D(): build('D_Verification_and_Results','Verification and Results Reference','Analog ECG classification system|Deliverable D. State: 28 December 2026.',f'# Verification and results\n\n{NOTE}'+chap('07_part7.md',20,21,22)+'\n\n'+chap('06_part6.md',19)+'\n\n'+re.search(r'(?ms)^## Appendix H\..*?(?=^## Appendix L)',R('build/10_appendices.md'))[0])
def E(): build('E_Paper_Guide','Scientific Paper Preparation Guide','Analog ECG classification system|Deliverable E. State: 28 December 2026.',f'# Paper preparation\n\n{NOTE}'+chap('08_part8.md',26,25,27)+'\n\n## References\n\n'+R('data/references.md'))
def F():
    d,o=tab('data/discrepancies.md'),tab('data/open_issues.md'); s=f'# Discrepancies and open issues\n\n{NOTE}## 1. How to use this register\n\nPart 2 lists statements that contradict each other and how the contradiction was settled. The more favourable number was never chosen without evidence. Part 3 lists what is missing, unverified or unsolved, with the risk it carries.\n\n**The three entries that matter most for a publication are D19/O5 (features chosen with the test set in view), O6 (S and F recall) and O1 (ReRAM statistics).**\n\n## 2. Discrepancies\n\n'
    for r in d[1:]: s+=f'### {r[0]}. {r[1]}\n\n- **Historical statement:** {r[2]}\n- **Latest evidence:** {r[3]}\n- **Final interpretation:** {r[4]}\n- **Source:** {r[5]}\n- **State:** {r[6]}\n\n'
    s+='## 3. Open issues\n\n'
    for k in ('High','Medium','Low'): s+=md([[r[0],r[1],r[2],r[3],r[4]] if r is o[0] or 1 else r for r in [o[0]]+[x for x in o[1:] if x[5].startswith(k)]],f'Open issues, risk {k.lower()}')+'\n\n'
    s+='\n'+chap('09_part9.md',28); build('F_Discrepancies_and_Open_Issues','Discrepancy and Open-Issues Register','Analog ECG classification system|Deliverable F. State: 28 December 2026.',s)
def X():
    pl=lambda rows:[[re.sub(r'[`]|\*\*','',c) for c in r] for r in rows]; n=lambda v:float(v) if re.fullmatch(r'\d+(\.\d+)?',v or '') else v
    res=[[c for c in r] for r in tab('data/results.md')]
    xlsx.write('Source_of_Truth.xlsx',[('Subsystems',pl(tab('data/truth.md')),[30,62,62,46]),('Configuration',pl(tab('data/config.md')),[34,62,58,30]),('Results',pl(res),[44,30,18,46,46,50]),('Discrepancies',pl(tab('data/discrepancies.md')),[6,24,46,50,54,44,18]),('Open issues',pl(tab('data/open_issues.md')),[6,18,56,44,50,18])])
    j=t.J('netlist_inventory.json')['subckts']; inv=[['Subcircuit','Task','First line','Last line','Uses','Transistors','MIM capacitors','MIM area um2','Poly resistors','ReRAM cells','Pins','Contains']]
    for k,d in j.items(): f=d['flat']; inv.append([k,t.DESC.get(k,''),d['lines'][0],d['lines'][1],d['used'],sum(v for a,v in f.items() if 'fet' in a and 'units' not in a),f.get('cap_mim_m3_1',0),round(f.get('cap_area_um2',0)),f.get('res_xhigh_po_0p69',0),f.get('ReRAM cell',0),' '.join(d['pins']),', '.join(f'{a} x{b}' for a,b in d['instances'].items())])
    dv=[['Subcircuit','Netlist line','Instance','Model','Nodes','W um','L um','Parallel']]+[[r['subcircuit'],int(r['line']),r['instance'],r['model'],r['nodes'],n(r['W'].rstrip('u')),n(r['L'].rstrip('u')),n(r['mult'] or '1')] for r in t.dev()]
    xlsx.write('C_netlist_inventory.xlsx',[('Subcircuits',inv,[22,40,10,10,8,12,14,14,14,12,60,60]),('Devices',dv,[20,12,14,34,34,10,10,10])]); print('spreadsheets',len(inv)-1,'subcircuits',len(dv)-1,'devices')
for k in sys.argv[1:] or 'BCDEFX': globals()[k]()
