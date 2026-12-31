"""the feature extractor drawn as an assembly (second drawing): functional groups are drawn compactly by genlay.build, stand in two columns, and are joined by one wiring channel between them (metal 3 vertical, metal 2 from the groups). Groups that own a feature capacitor stand at the lower edge, where the classifier is.
Left column mirrored, so that all pins look at the channel. Feature lines have grounded neighbours in the channel.
usage: assemble.py [name] -> <name>.mag, <name>_sch.spice, <name>_nets.json (default fxcore12)"""
import sys,json,re,math; A=sys.argv[1:]; sys.argv=['x']
import genlay as g; from genlay import U,Mag
NAME=A[0] if A else 'fxcore12'
def netlist():      # extractor with the new sampling switch (low-threshold PFET 0.42/1); the token ring keeps the old one
    return g.load()      # the v10 netlist already has it
R10=range(10)
GROUPS={      # name: (instances, row width, column)
 'bias':('b1 b2 bl0 bl1 bl2 bl3 bw0 bw1 bw2 bw3 b3 bv0 bv1 bv2 bv3 bv4 bv br bs bc',165,'L'),'lead0':('h0 ha0 hb0 hc0 hd0 he0 hf0 hg0 f0 g0',150,'L'),'lead1':('h1 ha1 hb1 hc1 hd1 he1 hf1 hg1 f1 g1',150,'L'),
 'ctl':(' '.join([f'k{i}' for i in range(1,10)]+['ka','kb']+[f'q{i}' for i in range(1,9)]+['cq6']+[f'p{i}' for i in range(1,6)]+[f'u{i}' for i in range(2,6)]),110,'R'),
 **{f'd_{k}':(k,60,'R') for k in ('ds','d1','d2','d3','d4','u1','c1','c2')},
 'rlog':(' '.join(['c3','c4','c5','rz']+[f'r{i}' for i in R10]+[f'rz{i}' for i in range(9)]+[f'rn{i}' for i in R10]+[f'ri{i}' for i in R10]),150,'R'),
 'ring':(' '.join([f'{a}{i}' for a in('w','cw','v','x') for i in R10]),165,'R'),'f3':('55 56 57 58',110,'R'),
 'rr':('t1 tr t2 t3 th te',190,'L'),'f02':('t4 t5 t6 t7 t8 t9',110,'L'),
 'hold0':('l01 l02 l03 l04',110,'L'),'f5':('l05 l06 l07 en0 l08',110,'L'),'hold1':('l11 l12 l13 l14',110,'R'),'f1':('l15 l16 l17 en1 l18',110,'R'),'mid':('61 62 71 72 73 74',110,'R')}
ORDER=dict(L=['lead0','lead1','bias','rr','hold0','f02','f5'],R=['rlog','d_c1','d_c2','ctl','d_ds','d_d1','d_d2','d_d3','d_d4','d_u1','ring','hold1','f3','f1','mid'])      # from top to bottom
FEAT=['f0','f1','f2','f3','f5','f6','f4','f7']; CR=g.CRIT['fxcore']
def shift(M,o,mir,dx,dy):      # copy the drawing M into o
    f=(lambda x:round(dx*U)-x) if mir else (lambda x:round(dx*U)+x); e=round(dy*U)
    for ly,q in M.r.items(): o.r.setdefault(ly,[]).extend((min(f(a),f(c)),b+e,max(f(a),f(c)),d+e) for a,b,c,d in q)
def main():
    D=netlist(); head,body=D['fxcore']; pins=head.split(); L={l.split()[0][1:]:l for l in body if l[:1]=='X'}; used=[a for v in GROUPS.values() for a in v[0].split()]; assert sorted(used)==sorted(L),(set(L)^set(used),[a for a in used if used.count(a)>1])
    nt=lambda l:['vss' if a=='0' else a for a in re.sub(r'\w+=(\{[^}]*\}|\S+)','',l).split()[1:-1]]; own={k:{a for i in v[0].split() for a in nt(L[i])} for k,v in GROUPS.items()}
    glob={a for k in own for a in own[k] if a in pins or a=='vss' or sum(a in q for q in own.values())>1}; B={}; sch=[]
    for k,(ins,W,col) in GROUPS.items():
        p=sorted(own[k]&glob-{'vss'}); c='G_'+k; D[c]=(' '.join(p),[L[i] for i in ins.split()]); g.CRIT[c]=[a for a in CR if a in own[k]]
        if k[:2]=='d_': cell={'ds':'fdly_ds','d1':'fdly_d1','d2':'fdly_d2','d3':'fdly_d3','d4':'fdly_ds','u1':'fdly_u1','c1':'fdly_c1','c2':'fdly_c2'}[k[2:]]; g.CRIT[c]=[k[2:]+'_x']; g.FIX[c]={k[2:]+'_c':g.FIX[cell]['c']}
        
        try: M,s,R,_,tx=g.build(c,W,name=c,D=D,ret=True)
        except KeyError as x_:      # a group of a single row has no ground trunk to tie inner shields to; its wires are short
            assert x_.args[0]=='vss'; print('no inner shields in',k); g.CRIT[c]=[]; M,s,R,_,tx=g.build(c,W,name=c,D=D,ret=True)
        if any('vss' in z['nets'] for z in R): own[k].add('vss')      # cells with their ground inside need a tap to the ground line as well
        sch+=s; bb=[f(z[i] for q in M.r.values() for z in q)/U for f,i in((min,0),(min,1),(max,2),(max,3))]; B[k]=dict(M=M,R=R,bb=bb)
    # ---- the channel: one metal 3 line per net that leaves a group; rails wide; features between grounded lines
    sig=[a for a in glob if a not in('vss','vdd')]; dig=sorted((a for a in sig if a not in CR and a not in FEAT),key=lambda a:min(ORDER['L'].index(k) if k in ORDER['L'] else 7+ORDER['R'].index(k) for k in own if a in own[k])); an=[a for a in FEAT if a in sig]+[a for a in CR if a in sig and a not in FEAT]
    lst=['vdd','vss']+dig+[z for a in an for z in('~',a)]+['~']; X={}; sh=[]; x=0.
    for a in lst:
        w=1.6 if a in('vdd','vss') else .4; x+=w/2
        if a=='~': sh.append(x)
        else: X[a]=x
        x+=w/2+(1. if a=='~' or a in an else .4)
    CW=x; gap=3.; Y={'L':0.,'R':0.}; O=Mag(); used_y=[]; taps={}; place={}; LT=[]
    for col in 'LR':
        for k in ORDER[col]:
            b=B[k]; x1,y1,x2,y2=b['bb']; mir=col=='L'; dx=(-gap+x1) if mir else (CW+gap-x1); dy=Y[col]-y2
            tp=[(a,r['ty'][a]) for a in own[k]&glob for r in (lambda q:q if a in('vss','vdd') else q[-1:] if a in FEAT else q[:1])([r for r in b['R'] if a in r['nets']])]
            if not mir:      # taps from the left end at their line, taps from the right start at theirs: move the group down until none meet
                for n_ in range(400):
                    dy=Y[col]-y2-.05*n_
                    if not any(abs(y+dy-t)<.5 and xl>X[a]-.6 for a,y in tp for t,xl in LT): break
                else: raise SystemExit('no free position for '+k)
                Y[col]-=.05*n_
            else: LT+=[(y+dy,X[a]) for a,y in tp]
            shift(b['M'],O,mir,dx,dy); Y[col]-=(y2-y1)+9.; place[k]=[round(v,2) for v in ((dx-x2,y1+dy,dx-x1,y2+dy) if mir else (x1+dx,y1+dy,x2+dx,y2+dy))]
            fx=(lambda v,dx=dx:dx-v) if mir else (lambda v,dx=dx:dx+v)
            for a in own[k]&glob:
                q=[r for r in b['R'] if a in r['nets']]; q=q if a in('vss','vdd') else q[-1:] if a in FEAT else q[:1]
                for r in q:
                    y=r['ty'][a]+dy; e_=.7 if a in('vss','vdd') else .25; O.b('metal2',X[a]-e_ if not mir else X[a]+e_,y-.16,fx(r['lx'][a]),y+.16); taps.setdefault(a,[]).append(y); a=='vss' and O.lab.append(('metal2',fx(r['lx'][a]),y,'vss'))
            for ly,lx,ly_,n in b['M'].lab:
                if n not in glob: O.lab.append((ly,fx(lx),ly_+dy,n))
    bot=min(Y.values())+9.; nv=0
    for a in taps:      # a net of the outside goes to the lower edge (features, supply, go) or to the left edge of the channel top (inputs)
        ys=taps[a]+([bot-2] if a in pins and a not in('ecg0','ecg1','trig','vb') else [2.] if a in pins else []); w=.8 if a in('vdd','vss') else .2; O.b('metal3',X[a]-w,min(ys)-.2,X[a]+w,max(ys)+.2)
        for y in taps[a]:
            for dx in ((-.5,0,.5) if w>.5 else (0,)): O.b('via2',X[a]+dx-.14,y-.14,X[a]+dx+.14,y+.14)
    vy=taps['vss']
    for x in sh: O.b('metal3',x-.2,min(vy)-.2,x+.2,max(vy)+.2)
    # the grounded lines are tied by metal 2 straps where a ground tap crosses the whole channel (right column); taps of the left column get their own straps
    k=0
    for y in sorted(set(vy)):
        if not any(abs(t-y)<.62 and t!=y for q in taps for t in taps[q] if q!='vss'):
            O.b('metal2',X['vss']-.7,y-.16,sh[-1]+.25,y+.16); k+=1
            for x in sh: O.b('via2',x-.14,y-.14,x+.14,y+.14)
    assert k>5,k
    ports=[p for p in pins if p in taps]+['vss']; lab=[('metal3',X[p],(bot-2 if p not in('ecg0','ecg1','trig','vb') else 2.),p) for p in ports if p!='vss']+[('metal3',X['vss'],max(vy),'vss')]; assert set(ports)==set(pins)|{'vss'}; O.lab=lab+[('metal3',X[a],taps[a][0],a) for a in glob if a not in ports]+O.lab; O.np=len(ports)
    O.write(f'{g.HERE}/{NAME}.mag',NAME); open(f'{g.HERE}/{NAME}_sch.spice','w').write(f"* schematic of {NAME} as drawn\n.subckt {NAME} {' '.join(ports)}\n"+'\n'.join(sch)+'\n.ends\n.end\n')
    xs=[v for q in O.r.values() for z in q for v in(z[0],z[2])]; ys=[v for q in O.r.values() for z in q for v in(z[1],z[3])]; w,h=(max(xs)-min(xs))/U,(max(ys)-min(ys))/U; json.dump(dict(pins=ports,w=w,h=h,place=place,channel=CW,cols=Y),open(f'{g.HERE}/{NAME}_nets.json','w')); print(f'{NAME}: {w:.0f} x {h:.0f} um = {w*h*1e-6:.4f} mm2, columns',{c:round(-v) for c,v in Y.items()},f'channel {CW:.0f} um with {len(lst)} lines, {k} ground straps')
main()
