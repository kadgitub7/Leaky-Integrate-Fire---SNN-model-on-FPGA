"""silicon area of the complete netlist by block, before layout: drawn device area from spice/ecg_system.spice plus the usual SKY130 surroundings (estimates, listed below). usage: area.py"""
import re,math,collections
T=open('spice/ecg_system.spice').read().replace('\n+',' '); D={}; 
for q in re.finditer(r'(?ms)^\.subckt (\S+) ([^\n]*)\n(.*?)^\.ends',T): D[q[1].lower()]=(q[2],q[3].split('\n'))
SI={'u':1.,'':1.,'n':1e-3}
def val(s): q=re.fullmatch(r'\{?([\d.eE+-]+)(u|n)?\}?',s); return float(q[1])*SI[q[2] or ''] if q else None
def par(l,e): 
    o={}
    for k,v in re.findall(r'(\w+)=(\{[^}]*\}|\S+)',l):
        x=v.strip('{}'); x=re.sub(r'(?<=\d)u\b','',x)
        try: o[k.lower()]=float(eval(x,{'sqrt':math.sqrt},dict(e)))
        except Exception: o[k.lower()]=None
    return o
C=collections.defaultdict(lambda:collections.defaultdict(float)); N=collections.defaultdict(collections.Counter)
def add(top,kind,a,n=1): C[top][kind]+=a; N[top][kind]+=n
def walk(name,top,e,k):
    head,body=D[name]; e={**par(head,{}),**e}
    for l in body:
        l=l.strip()
        if l[:1].upper()!='X': continue
        w=[x for x in re.sub(r'\w+=(\{[^}]*\}|\S+)','',l).split()]; dev=w[-1].lower(); p=par(l,e); n=(p.get('mult') or 1)*(p.get('m') or 1)*k; t=top or w[0].lower()
        if dev.startswith('sky130_fd_pr__'):
            W,L=p.get('w'),p.get('l'); d=dev[14:]
            if 'fet' in d:
                nf=max(1,round(W/10)) if W>12 else 1; sd=.29*2; add(t,'pfet' if d[0]=='p' else 'nfet',n*(W+.6)*(L*nf+sd*(nf+1)/2+.5)*(1.25 if d[0]=='p' else 1),n)      # diffusion, contacts, spacing; well edge for PFETs
            elif 'cap_mim' in d: add(t,'mim',n*(W+1.7)*(L+1.7),n); C[t]['pF']+=n*W*L*2e-3
            elif 'res' in d: add(t,'res',n*(.69+.9)*(L+4.4),n)
            else: add(t,d,n*1.,n)
        elif dev=='cell' or dev.startswith('cell'): add(t,'reram',n*2.6*2.6,n); walk_cell(dev,t,p,n)
        elif dev in D: walk(dev,t,{a:b for a,b in p.items() if a not in('m','mult') and b is not None},n)
        else: print('unknown',dev)
def walk_cell(dev,t,p,n): pass
walk('ecg_system',None,{},1); print('cell subcircuit:',[x for x in D['cell'][1] if x][:4] if 'cell' in D else '-')
print(f"{'block':8s}{'transistors':>12s}{'fet um2':>10s}{'MIM pF':>9s}{'MIM um2':>10s}{'res um2':>9s}{'ReRAM':>7s}{'cells um2':>10s}"); S=collections.Counter()
for t in sorted(C,key=lambda q:-sum(v for k,v in C[q].items() if k!='pF')):
    c,n=C[t],N[t]; f=c['nfet']+c['pfet']; print(f"{t:8s}{n['nfet']+n['pfet']:12.0f}{f:10.0f}{c['pF']:9.1f}{c['mim']:10.0f}{c['res']:9.0f}{n['reram']:7d}{c['reram']:10.0f}"); S.update(dict(fet=f,mim=c['mim'],res=c['res'],rr=c['reram'],n=n['nfet']+n['pfet'],pf=c['pF']))
print({k:round(v) for k,v in S.items()}); d=S['fet']+S['res']+S['rr']; print(f"device level {d:.0f} um2, MIM {S['mim']:.0f} um2 (metal 3-4, can lie over transistors that are not sensitive)"); print(f"with 60 % fill of the device level and capacitors beside it: {(d/.6+S['mim']/.85)*1e-6:.3f} mm2; capacitors on top where allowed (half): {(max(d/.6,S['mim']/.85)+.5*min(d/.6,S['mim']/.85))*1e-6:.3f} mm2")
