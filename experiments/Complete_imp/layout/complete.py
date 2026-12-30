"""independent check of the drawings: every *_sch.spice that a drawing script wrote (and that LVS compares with the drawing) is compared with the original system netlist, expanded on its own here: number of instances with equal names, transistor width per type, length and terminal nets, capacitance and resistor length per net pair. Folding, splitting into arrays and capacitor corrections (capfix, BAL) are allowed for and reported. usage: complete.py"""
import re,math,collections,sys,json; sys.argv=['x']; import genlay as g
def expand(src):      # own expansion, no dictionaries keyed by instance names
    D={}
    for l in src.replace('\n+',' ').split('\n'):
        w=l.split()
        if w[:1]==['.subckt']: cur=w[1]; D[cur]=([a for a in w[2:] if '=' not in a],{a.split('=')[0]:g.num(a.split('=')[1],{}) for a in w[2:] if '=' in a},[]); 
        elif w[:1]==['.ends']: cur=None
        elif w and w[0][0]=='X' and cur: D[cur][2].append(l)
    dup={k:[a for a,c in collections.Counter(l.split()[0].lower() for l in v[2]).items() if c>1] for k,v in D.items()}
    return D,{k:v for k,v in dup.items() if v}
def walk(D,name,env,mp,out,pre='',k=1):
    for l in D[name][2]:
        p={a.lower():g.num(b,env) for a,b in re.findall(r'(\w+)=(\{[^}]*\}|\S+)',l)}; w=re.sub(r'\w+=(\{[^}]*\}|\S+)','',l).split(); t=['vss' if a=='0' else mp.get(a,pre+a) for a in w[1:-1]]; d=w[-1]; m=int(p.pop('mult',1) or 1)*k
        if d=='rram': out.append(('rram_',t,p,m))
        elif d in D: walk(D,d,{**D[d][1],**p},dict(zip(D[d][0],t)),out,pre+w[0][1:].lower()+'_',m)
        else: out.append((d,t,p,m))
    return out
def table(L):
    T=collections.Counter()
    mid={t[0]:t[1] for d,t,p,m in L if d in('rram_','sky130_fd_pr_reram__reram_cell')}
    for d,t,p,m in L:
        if 'g5v0' in d and (t[0] in mid or t[2] in mid): x,y=(t[0],t[2]) if t[0] in mid else (t[2],t[0]); T['CELL',y,mid[x],t[1]]+=1; continue
        d=d.replace('sky130_fd_pr__','').replace('sky130_fd_pr_reram__','')
        if 'fet' in d: a,b=sorted((t[0],t[2])); T['FET',d,round(p['l'],3),a,t[1],b,t[3]]+=p['w']*m
        elif 'cap' in d: T['CAP',*sorted(t[:2])]+=g.cval(p['w'],p['l'])*m
        elif 'res_x' in d: T['RES']+=p['l']*m
        else: T['RRAM' if 'ram' in d else d]+=m
    return T
D,dup=expand(open(g.SRC).read()); print('double instance names in the netlist:',{k:v for k,v in dup.items()})
if __name__=='__main__':
    for f,c in (('fe9_10','fe9'),('fe2_10','fe2'),('rpeak_detector_v10','rpeak_detector_v10'),('fxcore11','fxcore'),('fxcore11','fxcore'),('iref9','iref9'),('iref10','iref9'),('bias9','bias9'),('c_halver','halver'),('wta','wta'),('cls10','classifier'),('cls11','classifier'),('cls12','classifier'),('cls13','classifier'),('cls15','classifier'),('core14','ecg_system')):
        try: s=open(f'{g.HERE}/{f}_sch.spice').read()
        except FileNotFoundError: print(f,'missing'); continue
        E,_=expand(s); E.pop('sky130_fd_pr_reram__reram_cell',None); MA={p:p for p in D[c][0]}; MB={p:p for p in E[f][0]}
        if c=='ecg_system':      # the whole core: names of the three renamed blocks and of the nets that leave no block; trim pins as set in the system netlist
            E[f][2][:]=[re.sub(r'^X(fe9|iref|bias) ',lambda q:{'fe9':'Xfe1 ','iref':'Xref ','bias':'Xdb '}[q[1]],l) for l in E[f][2]]; MB.update(b0='v09',b1='v09',b2='v09',b3='vss'); MA.update({'d_'+x:'nc_det_'+x for x in 'refr win h p n e e0 ph vth s gate sp arm w ew q rw cz d az'.split()},por1='nc_fe9_por',por2='nc_fe2_por',rs2='nc_fe2_rs',su='nc_iref_su')
        A=table(walk(D,c,D[c][1],MA,[])); B=table(walk(E,f,{},MB,[]))
        if 'vss' not in str(A)[:0]: pass
        na=collections.Counter(k[0] if isinstance(k,tuple) else k for k in A); bad=[]; cd=[]
        # inner nodes: names of split resistors differ, everything else is equal
        for k in set(A)|set(B):
            x,y=A.get(k,0),B.get(k,0)
            if k=='RRAM' or k[0] in('FET','CELL'): 
                if abs(x-y)>.02*max(x,.4)+.02: bad.append((k,round(x,2),round(y,2)))
            elif k[0]=='CAP':
                if x==0 or y==0: bad.append((k,round(x),round(y)))
                elif abs(x-y)>.01*x: cd.append((k[1:],round(y-x)))
            elif abs(x-y)>.005*x: bad.append((k,x,y))
        print(f'{f}: transistor groups {na["FET"]}, capacitors {na["CAP"]}, resistor length {A["RES"]:.0f}/{B["RES"]:.0f} um, ReRAM {A["RRAM"]}/{B["RRAM"]} | cells with row and column {na["CELL"]} | differences {len(bad)}',bad[:8],'| capacitors drawn differently on purpose, fF',cd[:12])
