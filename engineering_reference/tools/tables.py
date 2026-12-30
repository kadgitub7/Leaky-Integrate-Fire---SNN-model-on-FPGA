"""Tables of the appendices and of deliverable C, generated from data/. inventory(), sizes(), caps(), records(), scripts() -> Markdown"""
import json,csv,os,re,ast,glob; H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); J=lambda n:json.load(open(f'{H}/data/{n}',encoding='utf-8')); X=f'{H}/../experiments/Complete_imp'
DESC=dict(smt='Schmitt trigger',nor2='NOR gate (detector team)',nand2='NAND gate',inv='Inverter',fe9='Lead 1 amplifier with follower and reset',fe2='Lead 2 amplifier',ota5='Five-transistor OTA',ota5g='same, high-pass and inverter stages',ota5h='same, amplitude path',ota5m='same, re-trigger comparison',ota5v='same, threshold',ota5c='same, gate comparator',otaz='same, auto-zeroed slope comparator',otal='same, slope sensor',sinvz='Current-starved inverter',sinv='Current-starved inverter',tgate='Transmission gate',bias9='Bias levels of the detector',rpeak_detector_v10='R-peak detector',fsws='CMOS switch, low-threshold PFET',**{k:'v10 amplifier with low-threshold loads: '+v for k,v in {'ota5g_1': 'high-pass', 'ota5g_2': 'rectifier, positive half', 'ota5g_3': 'rectifier, inverting half', 'ota5g_4': 'rectifier, load of the inverting half', 'ota5_5': 'peak detector', 'ota5_6': 'peak detector, follower', 'ota5v_7': 'threshold', 'ota5v_8': 'threshold', 'ota5c_9': 'gate comparator', 'otal_10': 'slope sensor', 'otaz_11': 'slope comparator', 'ota5m_13': 're-trigger comparison', 'ota5h_14': 'amplitude path', 'ota5h_15': 'amplitude path', 'ota5h_16': 'amplitude path'}.items()},fi='Inverter',fnor='NOR gate',fnand='NAND gate',fsmt='Schmitt trigger',fsw='CMOS switch',fswb='CMOS switch, larger',fswl='Low-threshold NFET switch',ftsw='Switch with dummies',frs='Reset switch of a top plate',fdly='Delay cell',fdff='D flip-flop',fxcore='Feature extractor',halver='1.8 V to 0.88 V converter',iref9='Current reference',rram='ReRAM equation (behavioural)',rowdrv='Row driver',buf8='Buffer for the 1 to 2 pF features',buf16='Buffer for the larger features',neuron='Neuron with ReLU',rect='Rectifier for F4',sink='Output column amplifier',vcmbuf='Buffer for the column voltage',biasgen='Bias of the classifier',wta='Winner-take-all, one-hot output',latch='Output latch',seq='Sequencer',cell='1T1R cell',classifier='Complete classifier',ecg_system='Top level')
def inventory(full=False):
    s=J('netlist_inventory.json')['subckts']; o=['Table: Subcircuits of the final netlist','| Subcircuit | Lines | Task | Uses | Transistors | Capacitors | MIM area µm² |'+(' Pins |' if full else ''),'|---|---|---|--:|--:|--:|--:|'+('---|' if full else '')]
    for n,d in s.items():
        f=d['flat']; t=sum(v for k,v in f.items() if 'fet' in k and 'units' not in k); o.append(f"| `{n}` | {d['lines'][0]}–{d['lines'][1]} | {DESC.get(n,'')} | {d['used']:,} | {t:,} | {f.get('cap_mim_m3_1',0)} | {f.get('cap_area_um2',0):,.0f} |"+(f" `{' '.join(d['pins'][:24])}`{' …' if len(d['pins'])>24 else ''} |" if full else ''))
    miss=[n for n in s if n not in DESC]; print('no description:',miss) if miss else None; return '\n'.join(o)
def dev(): return list(csv.DictReader(open(f'{H}/data/devices.csv',encoding='utf-8')))
num=lambda t:float(t.rstrip('u')) if t and re.match(r'^[\d.]+u?$',t) else None
def sizes(blocks=('fe9','fe2','bias9','fdly','fxcore','iref9','halver','rowdrv','neuron','rect','sink','vcmbuf','biasgen','wta','seq')):
    D=dev(); out=[]
    for b in blocks:
        g={}
        for r in D:
            if r['subcircuit']!=b or 'fet' not in r['model']: continue
            m=r['model'].replace('sky130_fd_pr__',''); g.setdefault((m,r['W'].rstrip('u'),r['L'].rstrip('u'),r['mult'] or '1'),[]).append(r['instance'])
        o=[f'Table: Transistor sizes in `{b}` ({DESC[b].lower() if not DESC[b][:2].isupper() else DESC[b]})','| Model | W | L | × | Instances |','|---|--:|--:|--:|---|']
        for (m,w,l,k),v in g.items(): o.append(f"| {m} | {w} | {l} | {k} | {', '.join(v[:14])}{f' … ({len(v)} in total)' if len(v)>14 else ''} |")
        out.append('\n'.join(o))
    return '\n\n'.join(out)
def caps(all=False):
    D=dev(); g={}
    for r in D:
        w,l=num(r['W']),num(r['L'])
        if 'cap_mim' in r['model'] and w: g.setdefault((r['subcircuit'],w,l,int(r['mult'] or 1)),[]).append((r['instance'],r['nodes']))
    o=['Table: MIM capacitors','| Block | Size µm | pF | Instances (nodes) |','|---|---|--:|---|']
    for (b,w,l,k),v in g.items(): o.append(f"| `{b}` | {w:g} × {l:g} | {(2*w*l+.38*(w+l))/1e3*k:.2f} | {'; '.join(f'{i} ({n})' for i,n in v[:5])}{f' … ({len(v)} in total)' if len(v)>5 else ''} |")
    return '\n'.join(o)
def records():
    d=J('dataset_facts.json'); M=dict(N='N',L='N',R='N',e='N',j='N',A='S',a='S',J='S',S='S',V='V',E='V',F='F',Q='Q'); o=['Table: Annotated beats per record','| Record | Set | Lead 1 / lead 2 | N | S | V | F | Q |','|---|---|---|--:|--:|--:|--:|--:|']
    for k,v in d.items():
        if not isinstance(v,dict) or v.get('set') not in ('DS1','DS2'): continue
        c=dict.fromkeys('NSVFQ',0)
        for s,n in v['symbols'].items():
            if s in M: c[M[s]]+=n
        L=v['leads'][::-1] if v['leads'][0]!='MLII' else v['leads']; o.append(f"| {k} | {v['set']} | {L[0]} / {L[1]} | "+' | '.join(f'{c[q]:,}' for q in 'NSVFQ')+' |')
    return '\n'.join(o)
def scripts():
    out=[]
    for d,t in (('feature_extractor','FX/'),('classifier_v2','CL/'),('layout','LAY/')):
        o=[f'Table: Scripts in `{t}`','| Script | Purpose (from the first lines of the file, shortened) |','|---|---|']
        for f in sorted(glob.glob(f'{X}/{d}/*.py')):
            s=open(f,encoding='utf-8',errors='replace').read()
            try: q=' '.join((ast.get_docstring(ast.parse(s)) or '').split())
            except SyntaxError: q=''
            q=re.split(r'(?<=[a-z\)])\. |; | usage:|: ',q)[0]; q=q if len(q)<=130 else q[:127].rsplit(' ',1)[0]+' …'; q=re.sub(r'([|*`$_\\])',r'\\\1',q).replace('\\\\','').replace('\\`','`') if q else '(no description in the file; helper or early test)'; o.append(f"| `{os.path.basename(f)}` | {q} |")
        out.append('\n'.join(o))
    return '\n\n'.join(out)
