"""R-peak detector v10 = v9 with low-threshold PFET mirror loads in every amplifier (project units: w=..u l=..u). Reason: in the slow corner a standard PFET needs 575 mV at 15 pA; from 830 mV that leaves 66 mV across the input pair. LVT loads need 0.1 V (fast PFET) to 0.4 V (slow, 20 C) if they are long and narrow (t_load.py).
LOAD: instance -> (W, L, devices in series, parallel) of ONE load transistor. W/L_total = side current / 2.7 nA; area at least that of v9 where offset matters (LVT mismatch is 1.5x larger)."""
import sys,os,re; HERE10=os.path.dirname(os.path.abspath(__file__)); FXD=os.path.join(HERE10,'..','Complete_imp','feature_extractor'); sys.path.insert(0,FXD)
PL='sky130_fd_pr__pfet_01v8_lvt'
LOAD=dict(XO1=(.7,90,5,1),XO2=(1.2,90,4,1),XO3=(1.2,90,4,1),XO4=(1.2,90,4,1),XO5=(3,90,1,1),XO6=(.42,90,6,1),XO7=(1,90,10,1),XO8=(1,90,10,1),XO9=(4,80,2,1),XO10=(2,30,1,1),XO11=(2,40,1,1),XO13=(1,90,2,1),XO14=(.42,90,10,1),XO15=(.42,60,5,1),XO16=(.42,60,5,1))
TAIL=dict(XT2='w=0.42u l=10u',XT3='w=0.42u l=10u',XT4='w=0.42u l=10u',XT12='w=5u l=2u')      # twice the current where the larger loads would slow the path
if os.environ.get('T14'): TAIL['XT14']=f"w={os.environ['T14']}u l=2u"      # slope comparator: v9 had 2/2
M7=int(os.environ.get('M7','13'))
def subs(): import det; return {m[1]:m[0] for m in re.finditer(r'(?ms)^\.subckt (\S+) .*?^\.ends',det.subckts())}
def lvt(tx,name,s):   # one OTA type with its own loads: XM3 diode side, XM4 output side; series devices share the gate, source-side ones first
    W,L,ns,mu=s; L_=tx.split('\n'); o=[]
    for l in L_:
        w=l.split()
        if w and w[0] in('XM3','XM4'):
            dn,g=w[1],w[2]; n_=['vdd']+[f'{w[0].lower()}{i}' for i in range(ns-1)]+[dn]
            o+=[f'{w[0]}{"abcdefghijkl"[i]} {n_[i+1]} {g} {n_[i]} vdd {PL} w={W:g}u l={L:g}u'+(f' mult={mu}' if mu>1 else '') for i in range(ns)]
        else: o.append(l)
    o[0]=re.sub(r'^\.subckt \S+','.subckt '+name,o[0]); return '\n'.join(o)
def subckts(LOAD=LOAD,edit=lambda s:s):
    D=subs(); d=D['rpeak_detector_v9']; new=[]
    for x,s in LOAD.items():
        q=re.search(r'(?m)^%s (.*) (\S+)$'%x,d); ty=q[2]; nm=f'{ty}_{x[2:]}'; new.append(lvt(D[ty],nm,s)); d=d.replace(q[0],f'{x} {q[1]} {nm}')
    for x,z in TAIL.items(): d,k=re.subn(r'(?m)^(%s .* sky130\S+) .*$'%x,lambda m:m[1]+' '+z,d); assert k==1,x
    d,k=re.subn(r'(?m)^(XM7a .*fet_01v8) w=\S+ l=12u( mult=\d+)?$',r'\1 w=6u l=12u mult=%d'%M7,d); assert k==1      # floor = n Vt ln(M7/8): same 6 um fingers as the two reference followers (8 in all); v9 used 6.93 um fingers
    keep=[t for n,t in D.items() if not n.startswith('ota') and n!='rpeak_detector_v9']; return edit('\n'.join(keep+new+[d.replace('rpeak_detector_v9','rpeak_detector_v10')]))
# ---- amplifiers fe9 and fe2: same change. Main pair 75/3 x2 -> three 5/30 in series, x5 (about 2 nA per side): same open-loop gain as v9 in the typical corner (180 at rest, 163 at +200 mV; v9 180, 165), 176/88 instead of 95/60 in the slow one (t_amp.py). The closed-loop gain depends on it, so a different load would change every feature; slew follower and the two reset comparators (15 pA per side) 12/6 -> 0.42/90 x3
FE_MAIN=(5,30,3,5); FE_AUX=(.42,90,3,1)
def fe(tx):
    o=[]
    for l in tx.split('\n'):
        w=l.split()
        if w and w[0] in('XM3b','XM4b'): continue
        s=FE_MAIN if w and w[0] in('XM3a','XM4a') else FE_AUX if w and w[0] in('XLc','XLd','XHc','XHd','XGc','XGd') else None
        if s: W,L,ns,mu=s; n_=['vdd']+[f'{w[0].lower()}{i}' for i in range(ns-1)]+[w[1]]; o+=[f'{w[0]}{"abcdefghijkl"[i]} {n_[i+1]} {w[2]} {n_[i]} vdd {PL} w={W:g}u l={L:g}u'+(f' mult={mu}' if mu>1 else '') for i in range(ns)]
        else: o.append(l)
    t='\n'.join(o); W=os.environ.get('RSWIN','1')=='1'
    if W:      # upper comparator of the quick restore: v9 pulls its output DOWN with the transistor whose gate is the rising signal, so the low level rises with it and never reaches the Schmitt trigger in the slow corner (t_rs.py). Now the mirror image of the lower one, plus one inverter
        for x,y in ((r'^XHa ha vr (ht .*?) w=5\.33333u l=4u mult=3$',r'XHa ha lp \1 w=1u l=4u'),(r'^XHb hi lp (ht .*?) w=1u l=4u$',r'XHb hi vr \1 w=5.33333u l=4u mult=3'),(r'^XHi hi bh vdd vss smt$','XHi hi bhn vdd vss smt\nXHn bhn bh vdd vss inv')): t,k=re.subn('(?m)'+x,y,t); assert k==1,x
    return t
def winmap(v):      # {node: volts} of a settled state with the old upper comparator -> new one: it rests like the lower comparator
    v=dict(v)
    for p in {k.split('.')[0] for k in v if re.match(r'xfe\d\.',k)}:
        if f'{p}.bhn' in v: continue
        for a,b in [('ha','ga'),('hi','lo'),('ht','gt'),('xhi.mp','xgi.mp'),('xhi.mn','xgi.mn'),('bhn','gl')]+[(f'xh{q}{i}',f'xg{q}{i}') for q in 'cd' for i in (0,1)]:
            v.pop(f'{p}.{a}',None)
            if f'{p}.{b}' in v: v[f'{p}.{a}']=v[f'{p}.{b}']
    return v
def icwin(n):
    P=r'v\((xfe\d\.[^)]+)\)=(\S+)'; L=[l for l in n.split('\n') if l.startswith('.ic')]; v=dict(q for l in L for q in re.findall(P,l)); m=winmap(v)
    if not v: return n
    n='\n'.join(re.sub(r' ?'+P,'',l) if l.startswith('.ic') else l for l in n.split('\n')); n=re.sub(r'(?m)^\.ic\s*\n','',n); return n.replace('\n.tran','\n.ic '+' '.join(f'v({a})={b}' for a,b in m.items())+'\n.tran',1)
def patch(n,det=True,amp=True):   # a complete netlist with v9 blocks -> v10 blocks
    def sw(n,c,t): q=re.search(r'(?ms)^\.subckt %s [^\n]*\n.*?^\.ends[^\n]*'%c,n); assert q,c; return n[:q.start()]+t(q[0])+n[q.end():]
    if amp:
        for c in ('fe9','fe2'):
            if re.search(r'(?m)^\.subckt %s '%c,n): n=sw(n,c,fe)
    if amp and os.environ.get('RSWIN','1')=='1': n=icwin(n)
    if det:
        t=subckts(); D={m[1]:m[0] for m in re.finditer(r'(?ms)^\.subckt (\S+) .*?^\.ends',t)}
        n=sw(n,'rpeak_detector_v9',lambda _:'\n'.join(v for k,v in D.items() if k.startswith('ota') or k=='rpeak_detector_v10')); n=re.sub(r'(?m)^(Xdet .*)rpeak_detector_v9$',r'\1rpeak_detector_v10',n)
    return n
if __name__=='__main__': sys.argv=['x']; print(subckts())
