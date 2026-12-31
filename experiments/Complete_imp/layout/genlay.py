"""draws a block of spice/ecg_system.spice as SKY130 layout (Magic .mag) and writes the schematic for LVS.
How: the block is flattened; transistors stand in rows (length horizontal), matched devices interleaved A B B A; under every row lies a wiring channel (metal 1 down from the terminals, metal 2 tracks), nets of several rows are joined by vertical metal 3 trunks on the left. NFETs with their own body get a deep n-well. Capacitors above 30 x 30 um (limit of one MIM device) become arrays on one common plate, sized so that the capacitance stays the same.
usage: genlay.py subckt [row width um] [param=value ...]  -> layout/<name>.mag, <name>_sch.spice, <name>_nets.json"""
import re,sys,math,json,os
HERE=os.path.dirname(os.path.abspath(__file__)); SRC=os.path.join(HERE,'..','feature_extractor','spice',os.environ.get('NET','ecg_system_v12.spice'))      # NET=ecg_system.spice: first drawing
FOLD=0; PACK=None      # PACK: nets that leave their row (assemble_cls.py): the other nets of a row share wiring tracks
U=200      # 200 units per um (5 nm)
FET={'nfet_01v8':('nfet','n'),'nfet_01v8_lvt':('nfetlvt','n'),'pfet_01v8':('pfet','p'),'pfet_01v8_lvt':('pfetlvt','p'),'pfet_01v8_hvt':('pfethvt','p'),'nfet_g5v0d10v5':('mvnfet','n'),'pfet_g5v0d10v5':('mvpfet','p'),'nfet_05v0_nvt':('mvnnfet','n')}
MV=lambda d:'mv' if d[:2]!='pf' and d in('nfet_g5v0d10v5','nfet_05v0_nvt') or d=='pfet_g5v0d10v5' else ''      # thick oxide: own diffusion and tap types, wider spacings, never in one row with thin oxide
g5=lambda x:round(x*U)/U
def load():
    D={}
    for q in re.finditer(r'(?ms)^\.subckt (\S+) ?([^\n]*)\n(.*?)^\.ends',open(SRC).read().replace('\n+',' ')): D[q[1]]=(q[2],q[3].split('\n'))
    return D
def num(s,e):
    s=re.sub(r'(?<=\d)u\b','',s.strip('{}')); return float(eval(s,{'sqrt':math.sqrt},dict(e)))
def flat(D,name,e={},pre='',mp=None,k=1,o=None):
    o=[] if o is None else o; head,body=D[name]; pins=[p for p in head.split() if '=' not in p]; e={**{a:num(b,{}) for a,b in re.findall(r'(\w+)=(\S+)',head)},**e}; mp=mp or {p:p for p in pins}
    nn=lambda a:'vss' if a=='0' else mp.get(a) or pre+a
    for l in body:
        l=l.strip()
        if l[:1] in '*' or not l: continue
        p={a.lower():num(b,e) for a,b in re.findall(r'(\w+)=(\{[^}]*\}|\S+)',l)}; w=re.sub(r'\w+=(\{[^}]*\}|\S+)','',l).split(); dev=w[-1]; t=[nn(a) for a in w[1:-1]]; m=int((p.pop('mult',1) or 1)*(p.pop('m',1) or 1))*k
        if l[0]=='C': continue      # wiring estimates of the schematic: the real wiring replaces them
        assert l[0]=='X',l
        if dev in D: sub=[x for x in D[dev][0].split() if '=' not in x]; flat(D,dev,p,pre+w[0][1:].lower()+'_',dict(zip(sub,t)),m,o)
        else: o.append(dict(n=(pre+w[0][1:]).lower(),d=dev.replace('sky130_fd_pr__',''),t=t,m=m,**p))
    if not pre:      # two parts may share a name in the netlist (Xvcm: buffer and its capacitor); the dictionaries below need different ones
        seen={}
        for d in o: seen[d['n']]=k_=seen.get(d['n'],0)+1; d['n']+=f'__{k_}' if k_>1 else ''
    return o,pins
# ---- capacitors: c = 2 fF/um2 + .38 fF/um around the edge, from the PDK model (cap_mim_m3)
CA,CP=2.0,.38
def cval(w,l): return CA*w*l+CP*(w+l)
def split(w,l):   # n x n units whose sum has the same capacitance
    n=math.ceil(max(w,l)/27.5)
    if n==1: return 1,g5(w),g5(l)
    c=cval(w,l)/n/n; s=(-2*CP+math.sqrt(4*CP*CP+4*CA*c))/2/CA; return n,g5(s),g5(s)
CRIT={'fe9':['im','ip','vr'],'fe2':['im','ip','vr'],'fdly':['x'],'fxcore':['f0','f1','f2','f3','f5','f6','b1','b2','b3','b5','h7','m0','m1','g1','rr'],'rpeak_detector_v9':['d','s','q','cz'],'rpeak_detector_v10':['d','s','q','cz']}      # sensitive nets: their long wires lie between grounded shield lines (~)
FIX=json.load(open(HERE+'/capfix.json')) if os.path.exists(HERE+'/capfix.json') else {}      # wiring in parallel with a small capacitor (fF, from the extraction): the plates are drawn smaller by that much
BAL={'fe9_10':{'ip':87.},'fe2_10':{'ip':85.}}      # fF to ground: capacitors that make the stray load of the two amplifier inputs equal (mains rejection)
GAP={'fe9':['out'],'fe2':['out']}      # nets with little drive: an empty track on both sides
class Mag:
    def __init__(s): s.r={}; s.lab=[]; s.hint=[]; s.sh=[]
    def b(s,ly,x1,y1,x2,y2): x1,x2,y1,y2=min(x1,x2),max(x1,x2),min(y1,y2),max(y1,y2); s.r.setdefault(ly,[]).append(tuple(round(q*U) for q in (x1,y1,x2,y2)))
    def write(s,f,name):
        L=['magic','tech sky130B','magscale 1 2','timestamp 0']
        for ly,q in s.r.items(): L+=[f'<< {ly} >>']+['rect %d %d %d %d'%a for a in q]
        L+=['<< labels >>']+[x for i,(ly,x,y,n) in enumerate(s.lab) for x in [f'rlabel {ly} {round(x*U)-4} {round(y*U)-4} {round(x*U)+4} {round(y*U)+4} 0 {n}']+([f'port {i+1} nsew'] if i<s.np else [])]+(['<< properties >>','string MASKHINTS_URPM '+' '.join(str(round(v*U)) for z in s.hint for v in z)] if s.hint else [])+['<< end >>','']; open(f,'w').write('\n'.join(L))
def order(G):   # G: {device: count}, same size and body -> A B B A ...
    o=[]; left=dict(G); k=0
    while any(left.values()):
        ks=[a for a in G if left[a]]; ks=ks[::-1] if k%2 else ks
        for a in ks: o.append(a); left[a]-=1
        k+=1
    return o
def build(cell,Wmax=110.,par={},name=None,D=None,ret=False):      # D: other netlist than SRC; ret: return the drawing instead of writing it (assemble.py)
    name=name or cell; D=D or load(); dev,pins=flat(D,cell,par); vdd=next((p for p in pins if p.startswith('vdd') and p!='vdd09'),'vdd'); M=Mag(); pins=list(pins)+(['vss'] if 'vss' not in pins and any('vss' in d['t'] for d in dev) else []); sch=[]
    for d in dev:
        f=(FIX.get(name) or FIX.get(cell,{})).get(d['n']) if 'cap_mim' in d['d'] else None
        if f: c=cval(d['w'],d['l'])-f; d['w']=d['l']=(-2*CP+math.sqrt(4*CP*CP+4*CA*c))/2/CA
    for q,c in BAL.get(name,{}).items(): dev.append(dict(n='bal_'+q,d='cap_mim_m3_1',t=[q,'vss'],m=1,w=g5((-2*CP+math.sqrt(4*CP*CP+4*CA*c))/2/CA),l=g5((-2*CP+math.sqrt(4*CP*CP+4*CA*c))/2/CA)))
    for d in [d for d in dev if d['d']=='res_xhigh_po_0p69' and d['l']>95]:      # long resistors as equal pieces in series
        n=math.ceil(d['l']/90); dev.remove(d); q=[d['t'][0]]+[f"{d['n']}_j{i}" for i in range(1,n)]+[d['t'][1]]; dev+=[dict(d,n=f"{d['n']}_p{i}",l=d['l']/n,t=[q[i],q[i+1],d['t'][2]]) for i in range(n)]
    for d in dev:      # FOLD: wide transistors as several fingers of the same total width (classifier)
        if FOLD and d['d'] in FET and d['w']>FOLD: n=math.ceil(d['w']/FOLD); d['w']/=n; d['m']*=n
    fets=[d for d in dev if d['d'] in FET]; caps=[d for d in dev if 'cap_mim' in d['d']]; res=[d for d in dev if d['d']=='res_xhigh_po_0p69']; other=[d for d in dev if d not in fets and d not in caps and d not in res]; assert not other,other[:3]
    # ---- order the transistors
    cl={}
    for d in fets: d['w'],d['l']=g5(d['w']),g5(d['l']); kind=FET[d['d']][1]; b=d['t'][3]; iso=kind=='n' and b!='vss'; cl.setdefault((kind,iso,b if iso else MV(d['d'])+d['d'][-4:]*(d['d'][-3:]=='nvt'),d['w'],b,d['d'],d['l']),{})[d['n']]=d['m']
    by={d['n']:d for d in fets}; rows=[]; pr=lambda k:(k[0]=='n',k[1],k[2],-k[3],k[4]!=vdd,k[4],k[6])
    pitch=lambda d:d['l']+2*max(.145,.40-d['l']/2)+.29+(.45 if MV(d['d']) else .27)
    cur=None
    for k in sorted(cl,key=pr):
        for n in order(cl[k]):
            d=by[n]; w=pitch(d); extra=3. if cur and cur['last']!=d['t'][3] else 0.
            if not cur or cur['kind']!=(k[0],k[1],k[2]) or cur['x']+w+extra>Wmax or (cur['h']>2.2*d['w'] and cur['x']>.6*Wmax): cur=dict(kind=(k[0],k[1],k[2]),x=1.,h=d['w'],dev=[],last=None); rows.append(cur)
            cur['dev'].append(n); cur['x']+=w+extra+.4; cur['last']=d['t'][3]; cur['h']=max(cur['h'],d['w'])
        for n,m in cl[k].items(): d=by[n]; sch+=[f"X{n}_{i} {' '.join(d['t'])} sky130_fd_pr__{d['d']} w={d['w']:g} l={d['l']:g}" for i in range(m)]
    # ---- rows of capacitors
    cr=[]; cur=None
    eq=[d['w'] for d in caps]
    for d in sorted(caps,key=lambda d:(eq.count(d['w'])%2,-d['w'])):      # matched pairs first, side by side
        n,w,l=split(d['w'],d['l']); s=(n*w+(n-1)*1.,n*l+(n-1)*1.); d.update(n_=n,uw=w,ul=l,sz=s)
        for i in range(d['m']):
            if not cur or cur['x']+s[0]+3>max(Wmax,s[0]+3.1) : cur=dict(x=0.,dev=[]); cr.append(cur)
            cur['dev'].append(d); cur['x']+=s[0]+3.
        sch+=[f"X{d['n']}_{i} {d['t'][0]} {d['t'][1]} sky130_fd_pr__cap_mim_m3_1 w={w:g} l={l:g}" for i in range(n*n*d['m'])]
    # ---- place; T: terminals of a row (net, x, y where the vertical wire starts, layer)
    Y=0.; R=[]
    def tap(kind,x,H,net,T):   # contact column to the body, 0.29 wide, left edge at x
        a,c=('psubdiff','psubdiffcont') if kind=='n' else ('nsubdiff','nsubdiffcont'); a,c=mv+a,mv+c; H=max(H,.62); M.b(a,x,Y0,x+.29,Y0+H); M.b(c,x+.06,Y0+.12,x+.23,Y0+H-.12); M.b('locali',x+.06,Y0+.04,x+.23,Y0+H-.04); M.b('viali',x+.06,Y0+.12,x+.23,Y0+H-.12); T.append((net,x+.145,Y0+H-.06))
    for q in rows:
        kind,iso,_=q['kind']; H=max(by[n]['w'] for n in q['dev']); top=Y-(6.5 if iso or (R and R[-1]['iso']) else 1.6); Y0=top-H; T=[]; x=0. if not iso else 3.2; last=None; since=0.; well=None; x00=x; mv=MV(by[q['dev'][0]]['d']); gp=.45 if mv else .27; nw=.4 if mv else .25
        def endwell(x):
            if kind=='p' and well is not None: M.b('nwell',well-nw,Y0-nw,x+nw,Y0+max(H,.62)+nw)
        for n in q['dev']:
            d=by[n]; W,Lg=d['w'],d['l']; c=max(.145,.40-Lg/2); dn,g_,s_,bd=d['t']; ty,_=FET[d['d']]; df=mv+('ndiff' if kind=='n' else 'pdiff')
            if bd!=last:
                if last is not None: tap(kind,x,H,last,T); x+=.29; endwell(x); x+=1.9 if not mv else 3.2
                well=x; tap(kind,x,H,bd,T); x+=.29+gp; since=0.; last=bd
            elif since>9.: tap(kind,x,H,bd,T); x+=.29+gp; since=0.
            x0=x+c+.145; M.b(ty,x0,Y0,x0+Lg,Y0+W); M.b(df,x,Y0,x0,Y0+W); M.b(df,x0+Lg,Y0,x0+Lg+c+.145,Y0+W)
            for net,xc in ((s_,x0-c),(dn,x0+Lg+c)):
                a,b=Y0+.07,Y0+W-.07; M.b(df+'c',xc-.085,a,xc+.085,b); M.b('locali',xc-.085,a-.08,xc+.085,b+.08); M.b('viali',xc-.085,a,xc+.085,b); T.append((net,xc,b+.06))
            M.b('poly',x0,Y0+W,x0+Lg,Y0+W+.14); M.b('poly',x0,Y0-.25,x0+Lg,Y0); xg=x0+Lg/2; pw=max(Lg,.33); M.b('poly',xg-pw/2,Y0-.56,xg+pw/2,Y0-.24)
            M.b('polycont',xg-.085,Y0-.47,xg+.085,Y0-.30); M.b('locali',xg-.085,Y0-.56,xg+.085,Y0-.21); M.b('viali',xg-.085,Y0-.47,xg+.085,Y0-.30); T.append((g_,xg,Y0-.24)); x=x0+Lg+c+.145+gp; since+=Lg+.9
        tap(kind,x,H,last,T); x+=.29; endwell(x)
        if iso:      # own p-well: deep n-well with an n-well ring on vdd
            H_=max(H,.62); a,b,c_,d_=x00-.45,Y0-.75,x+.45,Y0+H_+.45; w=1.5
            for z in ((a-w,b-w,c_+w,b),(a-w,d_,c_+w,d_+w),(a-w,b,a,d_),(c_,b,c_+w,d_)): M.b('nwell',*z)
            M.b('dnwell',a-1.07,b-1.07,c_+1.07,d_+1.07); M.b('pwell',a,b,c_,d_)
            for xt in (a-w/2-.145,c_+w/2-.145): tap('p',xt,H,vdd,T)
        bot=Y0-(2.4 if iso else .8); tr=tracks(T,M,bot,R,cell); Y=bot-tr['h']; R.append(dict(iso=iso,**tr))
    # ---- poly resistors (2 kohm per square, 0.69 um wide), lying, several per row; drawn length = l - 0.16 um (what the extraction rule adds back)
    rr=[]; cur=None
    for d in sorted(res,key=lambda d:(-d['l'],d['n'])):
        for i in range(d['m']):
            w=g5(d['l'])-.16+4.32
            if not cur or cur['x']+w+1.6>max(Wmax,w+1.7): cur=dict(x=.3,dev=[]); rr.append(cur)
            cur['dev'].append((d,cur['x'])); cur['x']+=w+1.6
            sch.append(f"X{d['n']}_{i} {' '.join(d['t'])} sky130_fd_pr__res_xhigh_po_0p69 l={g5(d['l']):g}")
    for q in rr:
        Y0=Y-1.9-.69; T=[]
        for d,x in q['dev']:
            L=g5(d['l'])-.16; yc=Y0+.345; M.hint.append((x-.2,yc-.64,x+4.32+L+.2,yc+.64)); M.b('uhrpoly',x+2.16,Y0,x+2.16+L,Y0+.69)
            for net,a in ((d['t'][0],x),(d['t'][1],x+2.16+L)): M.b('xpolycontact',a,Y0,a+2.16,Y0+.69); M.b('locali',a,Y0,a+2.16,Y0+.69); xm=a+1.08; M.b('viali',xm-.085,yc-.2,xm+.085,yc+.2); T.append((net,xm,yc+.26))
        bot=Y0-.8; tr=tracks(T,M,bot,R,cell); Y=bot-tr['h']; R.append(dict(iso=False,**tr))
    for q in cr:
        H=max(d['sz'][1] for d in q['dev']); top=Y-2.4; Y0=top-H; T=[]; x=0.
        for d in q['dev']:
            n,w,l=d['n_'],d['uw'],d['ul']; sx,sy=d['sz']; b_=Y0+H-sy
            for i in range(n):
                for j in range(n): a,e=x+i*(w+1.),b_+j*(l+1.); M.b('mimcap',a,e,a+w,e+l); M.b('mimcapcontact',a+.4,e+.4,a+w-.4,e+l-.4)
            M.b('metal3',x-.25,b_-.25,x+sx+.25,b_+sy+.25); M.b('metal4',x+.2,b_+.2,x+sx-.2,b_+sy-.2); xa,xb=x+.3,x+sx-.6
            M.b('metal3',xa-.3,Y0-1.6,xa+.3,b_); M.b('metal4',xb-.3,Y0-2.1,xb+.3,b_+.5); M.b('via3',xb-.2,Y0-2.0,xb+.2,Y0-1.6); M.b('metal3',xb-.3,Y0-2.1,xb+.3,Y0-1.5); T+=[(d['t'][1],xa,Y0-1.5,'m3'),(d['t'][0],xb,Y0-2.0,'m3')]; x+=sx+3.
        bot=Y0-2.6; tr=tracks(T,M,bot,R,cell); Y=bot-tr['h']; R.append(dict(iso=False,**tr))
    # ---- which nets need a trunk was guessed as all nets in more than one row: draw
    nets={}
    for i,q in enumerate(R):
        for a in q['nets']: nets.setdefault(a,[]).append(i)
    multi=[a for a in nets if len(nets[a])>1 or a in TRUNK.get(cell,[])]; rail=[a for a in multi if a in('vss',vdd)]; sig=[a for a in multi if a not in rail]; sig.sort(key=lambda a:-len(nets[a])); cr_=[a for a in CRIT.get(cell,[]) if a in sig]; lst=rail+[z for a in sig if a not in cr_ for z in (('_'+a,a,a+'_') if a in GAP.get(cell,[]) else (a,))]+([z for a in cr_ for z in ('~'+a,a)]+['~'] if cr_ else [])
    if 'vss' in lst: lst.remove('vss'); lst=['vss']+lst
    tx={a:-1.6-.8*(len(lst)-1-i) for i,a in enumerate(lst)}
    for q in R: finish(q,M,tx)
    V=[y for q in R for y in q['sy']+([q['ty']['vss']] if 'vss' in q['nets'] else [])]
    for a in lst:
        if a not in nets and a[0]!='~': continue
        if a[0]=='~':      # shield trunk, tied to every ground track it crosses
            M.b('metal3',tx[a]-.2,min(V)-.2,tx[a]+.2,max(V)+.2); [M.b('via2',tx[a]-.14,y-.14,tx[a]+.14,y+.14) for y in V]; continue
        ys=[q['ty'][a] for q in R if a in q['nets']]+(V if a=='vss' else []); M.b('metal3',tx[a]-.2,min(ys)-(.2 if len(ys)>1 else .9),tx[a]+.2,max(ys)+.2)
    for p in pins:
        q=next((q for q in R if p in q['nets']),None)
        if q is None: print('pin without a device:',p); continue
        M.lab.append(('metal2',q['lx'][p],q['ty'][p],p))
    for a in nets:      # inner nets get their schematic name too (label without port), so that simulations can address them
        if a not in pins: q=R[nets[a][0]]; M.lab.append(('metal2',q['lx'][a],q['ty'][a],a))
    np_=len([p for p in pins if p in nets]); M.np=np_
    if ret: return M,sch,R,pins,tx
    M.write(f'{HERE}/{name}.mag',name); open(f'{HERE}/{name}_sch.spice','w').write(f"* schematic of {name} as drawn\n.subckt {name} {' '.join(pins)}\n"+'\n'.join(sch)+'\n.ends\n.end\n')
    xs=[a for r in M.r.values() for z in r for a in (z[0],z[2])]; ys=[a for r in M.r.values() for z in r for a in (z[1],z[3])]; w,h=(max(xs)-min(xs))/U,(max(ys)-min(ys))/U; json.dump(dict(pins=pins,w=w,h=h,rows=len(R),trunks=lst),open(f'{HERE}/{name}_nets.json','w')); print(f'{name}: {sum(d["m"] for d in fets)} transistors in {len(rows)} rows, {len(caps)} capacitors, {len(res)} resistors, {len(nets)} nets, {len(lst)} trunks, {w:.0f} x {h:.0f} um = {w*h*1e-6:.4f} mm2')
SHLD=set()      # set by assemble_cls.py: nodes that hold a voltage on a small capacitor
TRUNK={'iref9':['b0','b1','b2','b3']}      # pins with a single track that still get a piece of metal 3, for the wiring of the chip
GAP.setdefault('iref9',['b0','b1','b2','b3'])
def tracks(T,M,bot,R,name):
    n=sorted({t[0] for t in T}); g=2*len([a for a in GAP.get(name,[]) if a in n]); c=[a for a in CRIT.get(name,[]) if a in n]; sh=len(c)+1 if c else 0; 
    if PACK is not None:
        assert not c and not g; sc=[a for a in n if a in SHLD]; k0=5*len(sc); xe=max(t[1] for t in T)+.5; iv=sorted((min(t[1] for t in T if t[0]==a) if a not in PACK else -1e9,max(t[1] for t in T if t[0]==a),a) for a in n if a not in SHLD); iv=[z for z in iv if z[0]<-1e8][::-1]+[z for z in iv if z[0]>-1e8]; iv=sorted(iv,key=lambda z:(z[0],-z[1])); L=[]; P={}      # left edge method
        for x1,x2,a in iv:
            k=next((i for i,e in enumerate(L) if x1>e+.9),None)
            if k is None: L.append(x2); k=len(L)-1
            else: L[k]=x2
            P[a]=k+k0
        for i,a in enumerate(sc): P[a]=5*i+2; M.sh+=[(bot-.25-.5*(5*i),xe),(bot-.25-.5*(5*i+4),xe)]      # held nodes first: ground, empty, node, empty, ground. The ground tracks are drawn by the assembly, which ties them to the ground line
        return dict(T=T,bot=bot,nets=n,crit=[],gap=[],P=P,h=.5*(len(L)+k0)+.4)
    return dict(T=T,bot=bot,nets=n,crit=c,gap=GAP.get(name,[]),h=.5*(len(n)+sh+g)+.4)
def finish(q,M,tx):   # one metal-2 track per net of the row, vertical wires down to it
    q['ty'],q['lx']={},{}; order_=sorted([a for a in q['nets'] if a not in q['crit']],key=lambda a:(a not in tx,min(t[1] for t in q['T'] if t[0]==a)))+([z for a in q['crit'] for z in ('~',a)]+['~'] if q['crit'] else []); order_=[z for a in order_ for z in (('_',a,'_') if a in q['gap'] else (a,))]; q['sy']=[]; xm=max([t[1] for t in q['T'] if t[0] in q['crit']],default=0)
    for i,a in (enumerate(order_) if 'P' not in q else sorted((k,a) for a,k in q['P'].items())):
        y=q['bot']-.25-.5*i
        if a=='_': continue
        if a=='~': M.b('metal2',tx['vss']-.25,y-.16,xm+.25,y+.16); M.b('via2',tx['vss']-.14,y-.14,tx['vss']+.14,y+.14); q['sy'].append(y); continue
        q['ty'][a]=y; X=[t for t in q['T'] if t[0]==a]; x1,x2=min(t[1] for t in X),max(t[1] for t in X); lo=tx[a] if a in tx else x1; M.b('metal2',min(lo,x1)-.25,y-.16,x2+.25,y+.16); q['lx'][a]=x1
        if a in tx: M.b('via2',tx[a]-.14,y-.14,tx[a]+.14,y+.14)
        for t in X:
            if len(t)==4: M.b('metal3',t[1]-.3,y-.2,t[1]+.3,t[2]); M.b('via2',t[1]-.14,y-.14,t[1]+.14,y+.14)
            else: M.b('metal1',t[1]-.13,y-.16,t[1]+.13,t[2]); M.b('via1',t[1]-.13,y-.13,t[1]+.13,y+.13)
if __name__=='__main__': a=sys.argv[1:]; build(a[0],float(a[1]) if len(a)>1 and '=' not in a[1] else 110.,{k:float(v) for k,v in (x.split('=') for x in a if '=' in x and x[:3]!='as=')},next((x[3:] for x in a if x[:3]=='as='),None))
