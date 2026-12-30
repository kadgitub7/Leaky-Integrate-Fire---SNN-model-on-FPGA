"""the classifier drawn as an assembly: conditioning of the 8 features, bias rows, both ReRAM arrays, 64 neurons, 5 sinks, decision, latches, sequencer, power gate; two columns of groups around one wiring channel (as assemble.py).
The heavy row lines are wide, and every row amplifier has its own sense line from the array back to its feedback resistor (nets with the ending _k are joined with the row line at the array), so the resistance of the row wire is inside the feedback loop.
usage: assemble_cls.py  -> <NAME>.mag, <NAME>_sch.spice, <NAME>_nets.json"""
import sys,json,re,math; sys.argv=['x']
import genlay as g; from genlay import U,Mag; import genarr; from assemble_shift import shift
g.FOLD=16.7; NAME=__import__('os').environ.get('NAME','cls15'); ROWN=[f'r{a}{i}' for a in 'np' for i in range(9)]; KS=[a+'_k' for a in ROWN]; RAIL=('vss','vdd','vdda')
RW=5.; WIDE={**{a+q:RW for a in RAIL for q in('','~')},**{a:1.6 for a in ROWN},'vcm':.8}
HELD=[f'f{i}' for i in range(8)]; EDGE=['stb','go']; OUTL=[f'{a}{i}' for a in 'oy' for i in range(5)]; g.SHLD=set(HELD)|{'vrh','stb'}      # nodes that only a capacitor holds during a classification: grounded neighbours everywhere (cls11 had them beside the enable line: up to 19 mV). EDGE: lines that switch around the decision, shielded the same way (cls12 had the strobe beside the bias line nb of the decision circuit, 109 fF). OUTL: class lines, between two grounded lines. The latches are a group of their own: in cls13 the inner node of N's latch lay beside the mirror gate of V's sink (11 fF), so N winning pushed V's current from 42 to 53 uA and V was stored
NW=float(__import__('os').environ.get('NW','200'))
def main():
    D=g.load(); head,body=D['classifier']; pins=head.split(); L={}
    for l in body:
        if l[:1]=='X' and l.split()[-2:-1]!=['cell'] and ' cell' not in l: k=l.split()[0][1:]; k+='b' if k in L else ''; assert k not in L; L[k]='X'+k+' '+' '.join(l.split()[1:])
    cells=[l for l in body if ' cell' in l]
    for k,l in L.items():      # feedback and following resistors look at the sense line
        if 'res_xhigh' in l: w=l.split(); L[k]=' '.join([w[0]]+[a+'_k' if a in ROWN else a for a in w[1:4]]+w[4:])
    G={}; taken=set()
    def grp(n,f,W,col): q=[k for k in L if k not in taken and f(k)]; taken.update(q); G[n]=(q,W,col)
    names=list(L); bias=[k for k in names if re.fullmatch(r'b[1234][abcd]|p8|n8',k)]
    grp('bias8',lambda k:k in bias,150,'L')
    for i in range(8): grp(f'cond{i}',lambda k:k in(f'b{i}',f'du{i}',f'n{i}',f'p{i}',f'h{i}') or re.fullmatch(rf'r\w_{i}[abcd]',k),200,'L')
    for j in range(4): grp(f'neu{j}',lambda k:k in [f'u{i}' for i in range(16*j,16*j+16)],NW,'R')
    left=[k for k in L if k not in taken]; print('rest:',left)
    grp('pwr',lambda k:k in('PG','EP','EN','seq','bias') or k[:3]=='vcm' or 'seq' in k,190,'R'); grp('lat',lambda k:re.fullmatch(r'l\d',k),190,'R'); grp('out',lambda k:True,190,'R')
    ORDER=dict(L=['cond0','cond1','cond2','cond3','X1','cond4','cond5','cond6','cond7','bias8'],R=['pwr']+[f'neu{j}' for j in range(4)]+['X2','out','lat'])
    nt=lambda l:['vss' if a=='0' else a for a in re.sub(r'\w+=(\{[^}]*\}|\S+)','',l).split()[1:-1]]; own={k:{a for i in v[0] for a in nt(L[i])} for k,v in G.items()}
    B={}; sch=[]
    for n,lay in(('X1',1),('X2',2)):      # the arrays as groups: rows on metal 2 to the channel, columns through tracks under the array
        M,s,rows,cols,X,top,H,tapx=genarr.arr(lay,True); sch+=s; T=[(c,X(c,.76),-.3) for c in cols]; R=[dict(nets=[r],ty={r:i*H+1.85},lx={r:.3}) for i,r in enumerate(rows)]+[dict(nets=['vss'],ty={'vss':top+2.05},lx={'vss':tapx[0]}),dict(nets=['vdda'],ty={'vdda':top+1.18},lx={'vdda':.3})]
        tr=dict(iso=False,**g.tracks(T,M,-1.4,[],n)); g.finish(tr,M,{}); R.append(tr)
        # one track per column gets its line to the channel by the tap itself
        own[n]=set(rows)|set(cols)|{'vss','vdda'}; M.lab=[]; bb=[f(z[i] for q in M.r.values() for z in q)/U for f,i in((min,0),(min,1),(max,2),(max,3))]; B[n]=dict(M=M,R=R,bb=bb)
    for a in KS:
        if a in {x for k in G for x in own[k]}: own['X1' if a[:-2] in own['X1'] else 'X2'].add(a)
    for n in('X1','X2'):
        for r in list(B[n]['R']):
            for a in list(r['nets']):
                if a+'_k' in own[n]: B[n]['R'].append(dict(nets=[a+'_k'],ty={a+'_k':r['ty'][a]-.8},lx={a+'_k':.3}))
    glob={a for k in own for a in own[k] if a in pins or a=='vss' or sum(a in q for q in own.values())>1}; assert set(KS)<=glob,set(KS)-glob
    for k,(ins,W,col) in G.items():
        c='G_'+k; D[c]=('',[L[i] for i in ins]); g.PACK=None
        if any('vss' in z['nets'] for z in g.build(c,W,name=c,D=D,ret=True)[2]): own[k].add('vss')      # cells like the neuron have their ground inside: such a group needs a tap to the ground line too, the substrate is no wire
        p=sorted(own[k]&glob-{'vss'}); D[c]=(' '.join(p),[L[i] for i in ins]); g.PACK=None; R=g.build(c,W,name=c,D=D,ret=True)[2]; g.PACK={a for a in {q for z in R for q in z['nets']} if a in glob or a=='vss' or sum(a in z['nets'] for z in R)>1}; M,s,R,_,tx=g.build(c,W,name=c,D=D,ret=True); R+=[dict(nets=['vss'],ty={'vss':y},lx={'vss':x}) for y,x in M.sh]; M.sh and own[k].add('vss'); sch+=s; bb=[f(z[i] for q in M.r.values() for z in q)/U for f,i in((min,0),(min,1),(max,2),(max,3))]; B[k]=dict(M=M,R=R,bb=bb)
    kk={k:i for i,k in enumerate(ORDER['L']+ORDER['R'])}; sig=sorted(glob-set(RAIL),key=lambda a:(a not in ROWN,a not in KS,'X2' in [k for k in own if a in own[k]],min(kk[k] for k in own if a in own[k]),a)); sig=[a for a in sig if a not in HELD+EDGE+OUTL]; lst=['vdda','vdd','vss']+[z for a in HELD for z in('#',a)]+['#']+sig+[z for a in EDGE for z in('%',a)]+['%']+OUTL+['%']; X={}; x=0.; SHX=[]; SHE=[]
    for a in lst+[a+'~' for a in('vss','vdd','vdda')]: w=WIDE.get(a,.4); e_=.6 if a in HELD+EDGE or a in '#%' else 1.2 if a in pins and a!='vdda' and a!='vss' else 0.; x+=w/2+e_; (SHX.append(x) if a=='#' else SHE.append(x) if a=='%' else X.update({a:x})); x+=w/2+.4+e_      # room beside every line that leaves the block. The rails run on both sides of the channel, name~ = right side
    CW=x; gap=3.; Y={'L':0.,'R':0.}; O=Mag(); taps={}; m2={}; place={}; LT=[]; W2=lambda a:WIDE.get(a,.4)/2
    pick=lambda b,a:(lambda q:q if a in RAIL else q[:1])([r for r in b['R'] if a in r['nets']])
    for col in 'LR':
        for k in ORDER[col]:
            b=B[k]; x1,y1,x2,y2=b['bb']; mir=col=='L'; dx=(-gap+x1) if mir else (CW+gap-x1); dy=Y[col]-y2; S_=(lambda a:a) if mir else (lambda a:a+'~' if a in RAIL else a); tp=[(a,r['ty'][a]) for a in sorted(own[k]&glob) for r in pick(b,a)]
            if not mir:
                for n_ in range(4000):
                    dy=Y[col]-y2-.05*n_
                    if not any(abs(y+dy-t)<.5 and xl>X[S_(a)]-W2(a)-.45 for a,y in tp for t,xl in LT): break
                else: raise SystemExit('no free position for '+k)
                Y[col]-=.05*n_
            else: LT+=[(y+dy,X[a]+W2(a)) for a,y in tp]
            shift(b['M'],O,mir,dx,dy); Y[col]-=(y2-y1)+6.; place[k]=[round(v,2) for v in ((dx-x2,y1+dy,dx-x1,y2+dy) if mir else (x1+dx,y1+dy,x2+dx,y2+dy))]; fx=(lambda v,dx=dx:dx-v) if mir else (lambda v,dx=dx:dx+v)
            O.hint+=[(min(fx(p),fx(r)),q+dy,max(fx(p),fx(r)),s_+dy) for p,q,r,s_ in b['M'].hint]
            for a in sorted(own[k]&glob):
                for r in pick(b,a): y=r['ty'][a]+dy; e_=W2(a)+.05; Xa=X[S_(a)]; O.b('metal2',Xa-e_ if not mir else Xa+e_,y-.16,fx(r['lx'][a]),y+.16); taps.setdefault(S_(a),[]).append(y); m2.setdefault(a,[]).append([k,abs(Xa-fx(r['lx'][a])),abs(Xa-fx(max((t[1] for t in r['T'] if t[0]==a),default=r['lx'][a]))) if 'T' in r else abs(Xa-fx(r['lx'][a]))]); a=='vss' and O.lab.append(('metal2',fx(r['lx'][a]),y,'vss'))
            for ly,lx,ly_,n in b['M'].lab:
                if n not in glob: O.lab.append((ly,fx(lx),ly_+dy,n))
    bot=min(Y.values())+6.
    vsl=[]; SY={a:(6+i*(RW+1),bot-9-i*(RW+1)) for i,a in enumerate(RAIL)}      # height of the straps that join both sides of a rail, above and below the groups
    def vias(ly,a,b,c,d,p):      # array of 0.2 um vias
        for i in range(int((c-a)/p)):
            for j in range(int((d-b)/p)): x_,y_=a+p/2+i*p,b+p/2+j*p; O.b(ly,x_-.14 if ly=='via2' else x_-.2,y_-.14 if ly=='via2' else y_-.2,x_+.14 if ly=='via2' else x_+.2,y_+.14 if ly=='via2' else y_+.2)
    for a in taps:
        ys=taps[a]+([2.] if a in pins else []); w=W2(a); b_=a.rstrip('~')
        if b_ in RAIL:
            y0,y1=min(SY[b_][1],SY[b_][1])-RW/2,SY[b_][0]+RW/2; O.b('metal3',X[a]-w,y0,X[a]+w,y1); O.b('metal4',X[a]-w,y0,X[a]+w,y1); vias('via3',X[a]-w+.3,y0+.3,X[a]+w-.3,y1-.3,1.4)      # metal 3 and 4 in parallel over the whole height
            if a==b_:
                for y in SY[a]: O.b('metal5' if False else 'metal2',X[a]-w,y-RW/2,X[a+'~']+w,y+RW/2)
            for y in SY[b_]: vias('via2',X[a]-w+.3,y-RW/2+.3,X[a]+w-.3,y+RW/2-.3,.7)
        else: O.b('metal3',X[a]-w,min(ys)-.2,X[a]+w,max(ys)+.2)
        for y in taps[a]:
            for dx in ((-1.8,-1.2,-.6,0,.6,1.2,1.8) if w>2 else (-.5,0,.5) if w>.7 else (0,)): O.b('via2',X[a]+dx-.14,y-.14,X[a]+dx+.14,y+.14)
    # grounded lines between the feature lines, tied to the ground rail by metal 2 straps where no other tap crosses
    al=sorted(y for q in taps.values() for y in q); used=[]
    for nm,NN,SX,rail in (('feature lines',HELD,SHX,'vss'),('strobe, start and class lines',EDGE+OUTL,SHE,'vss~')):
        ly_=[y for a in NN for y in taps[a]+([2.] if a in pins else [])]; yb,yt=min(ly_)-3,max(ly_)+1.5; st=[]; y=yt-.5; far=SX[-1]+.25 if rail=='vss' else SX[0]-.25; nr=X[rail]-1.6 if rail=='vss' else X[rail]+1.6
        for x in SX: O.b('metal3',x-.2,yb,x+.2,yt)
        while y>yb+.5:
            if all(abs(y-t)>.62 for t in al+used) and (not st or st[-1]-y>12.): st.append(y); used.append(y); O.b('metal2',min(nr,far),y-.16,max(nr,far),y+.16); [O.b('via2',x-.14,y-.14,x+.14,y+.14) for x in SX+[X[rail]+d for d in(-1.2,-.6,0,.6,1.2)]]
            y-=.1
        print('ground straps of the',nm+':',len(st),'over',round(yt-yb),'um, largest distance',round(max(a-b for a,b in zip([yt]+st,st+[yb])),1))
    ports=[p for p in pins if p in taps]+['vss']; print('pins without a tap:',set(pins)-set(ports)); O.lab=[('metal3',X[p],2.,p) for p in ports]+[('metal3',X[a],taps[a][0],a) for a in sorted(glob) if a not in ports and a not in KS and a!='vdd']+[('metal3',X['vdd'],2.,'vdd')]+O.lab; O.np=len(ports); O.write(f'{g.HERE}/{NAME}.mag',NAME)
    sch=[re.sub(r'\b(r[np]\d)_k\b',r'\1',l) for l in sch]
    open(f'{g.HERE}/{NAME}_sch.spice','w').write(f"* schematic of {NAME} as drawn\n.subckt sky130_fd_pr_reram__reram_cell TE BE area_ox=0\n.ends\n.subckt {NAME} {' '.join(ports)}\n"+'\n'.join(sch)+'\n.ends\n.end\n')
    xs=[v for q in O.r.values() for z in q for v in(z[0],z[2])]; ys=[v for q in O.r.values() for z in q for v in(z[1],z[3])]; w,h=(max(xs)-min(xs))/U,(max(ys)-min(ys))/U
    json.dump(dict(pins=ports,w=w,h=h,place=place,channel=CW,X=X,taps=taps,m2=m2),open(f'{g.HERE}/{NAME}_nets.json','w')); json.dump(SY,open(f'{g.HERE}/{NAME}_sy.json','w')); print(f'{NAME}: {w:.0f} x {h:.0f} um = {w*h*1e-6:.4f} mm2, columns',{c:round(-v) for c,v in Y.items()},f'channel {CW:.0f} um with {len(lst)} lines,',len(cells),'cells'); print({k:[round(v[2]-v[0]),round(v[3]-v[1])] for k,v in place.items()})
main()
