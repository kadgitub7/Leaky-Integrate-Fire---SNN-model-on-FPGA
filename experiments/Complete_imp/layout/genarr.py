"""ReRAM crossbar with one 5 V access transistor per cell (w 3, l 0.5), from the cells of the netlist: rows on metal 2, columns on metal 1, ReRAM between the two, gates as continuous poly lines on vdda.
Cell pitch 1.2 x 3.3 um; two neighbouring columns share the row contact. usage: genarr.py layer(1|2)  -> layout/xbar<layer>.*"""
import sys; from genlay import *
def arr(layer,ret=False):
    M=Mag(); C=[l.split() for l in open(SRC) if re.match(r'X[cd]\S+ \S+ \S+ vdda cell',l)]; L1=[w for w in C if re.fullmatch(r'c\d+',w[2])]; C=L1 if layer==1 else [w for w in C if w not in L1]
    rows=list(dict.fromkeys(w[1] for w in C)); cols=list(dict.fromkeys(w[2] for w in C)); have={(w[1],w[2]):w[0] for w in C}; name=f'xbar{layer}'; P,H=2.4,3.3; nr=len(rows); top=nr*H; xs={}; sch=[]; tapx=[]; x=0.
    for k in range(0,len(cols)+len(cols)%2,2):
        if (k//2)%8==0: tapx.append(x+.45); x+=1.2
        for s in (0,1):
            if k+s<len(cols): xs[cols[k+s]]=(x,s)
        x+=P
    tapx.append(x+.45); W=x+1.2
    for a in tapx: M.b('mvpsubdiff',a-.145,0,a+.145,top); M.b('mvpsubdiffcont',a-.085,.2,a+.085,top-.2); M.b('locali',a-.085,.1,a+.085,top-.1); M.b('viali',a-.085,.2,a+.085,top-.2); M.b('metal1',a-.145,.1,a+.145,top+2.25); M.b('via1',a-.13,top+1.9,a+.13,top+2.2)
    M.b('metal2',tapx[0]-.2,top+1.85,tapx[-1]+.2,top+2.25); M.lab.append(('metal2',tapx[0],top+2.05,'vss'))
    X=lambda c,d: xs[c][0]+(d if xs[c][1]==0 else P-d)
    for i,r in enumerate(rows):
        y=i*H; M.b('metal2',0,y+.7,W,y+3.); M.lab.append(('metal2',.3,y+1.5,r))
        for c in cols:
            if (r,c) not in have: continue
            e=0. if c!=cols[-1] or xs[c][1] else .15      # a single last column has its own row contact
            q=lambda ly,a,y1,b,y2: M.b(ly,X(c,a),y+y1,X(c,b),y+y2)
            q('mvnfet',.51,0,1.01,3.); q('mvndiff',.17,0,.51,3.); q('mvndiff',1.01,0,1.2+(e and .19),3.); q('mvndiffc',.235,.1,.405,2.9); q('mvndiffc',1.115,.1,1.2+(e and .085),2.9); q('locali',.235,.02,.405,2.98); q('locali',1.115,.02,1.2+(e and .085),2.98)
            q('viali',.235,.1,.405,.4); q('viali',1.115,.8,1.2+(e and .085),2.9); q('metal1',.19,.03,.45,.47); q('via1',.19,.12,.45,.38); q('metal1',1.07,.7,1.2+(e and .13),3.); q('via1',1.07,.8,1.2+(e and .13),2.9); q('metal2',.16,0,.92,.5); q('reram',.63,.12,.89,.38)
            sch+=[f'Xa{i}_{c} {r} vdda m{i}_{c} vss sky130_fd_pr__nfet_g5v0d10v5 w=3 l=0.5',f'Xr{i}_{c} m{i}_{c} {c} sky130_fd_pr_reram__reram_cell area_ox=0.0676']
    for c in cols: M.b('metal1',X(c,.60),-.6,X(c,.92),top); M.b('poly',X(c,.51),-.2,X(c,1.01),top+1.2); a=X(c,.76); M.b('polycont',a-.085,top+.75,a+.085,top+.92); M.b('locali',a-.085,top+.65,a+.085,top+1.02); M.b('viali',a-.085,top+.75,a+.085,top+.92); M.lab.append(('metal1',a,-.4,c))
    M.b('poly',X(cols[0],.51),top+.65,max(X(cols[-1],1.01),X(cols[-1],.51)),top+1.2)
    # gate strap on metal 1 above the columns (columns end at the top row)
    for c in cols: a=X(c,.76); M.b('metal1',a-.13,top+.65,a+.13,top+1.35)
    for s in range(len(tapx)-1): lo=min([X(c,.76) for c in cols if tapx[s]<X(c,.76)<tapx[s+1]]); hi=max([X(c,.76) for c in cols if tapx[s]<X(c,.76)<tapx[s+1]]); M.b('metal1',lo-.13,top+1.,hi+.13,top+1.35); M.b('via1',lo-.13,top+1.05,lo+.13,top+1.31)
    M.b('metal2',0,top+1.,W,top+1.36); M.lab.append(('metal2',.3,top+1.18,'vdda')); pins=['vss']+rows+cols+['vdda']; M.np=len(pins)
    if ret: return M,sch,rows,cols,X,top,H,tapx
    M.write(f'{HERE}/{name}.mag',name)
    open(f'{HERE}/{name}_sch.spice','w').write(f"* {name}\n.subckt sky130_fd_pr_reram__reram_cell TE BE area_ox=0\n.ends\n.subckt {name} {' '.join(pins)}\n"+'\n'.join(sch)+'\n.ends\n.end\n'); print(name,nr,'rows',len(cols),'columns',len(C),'cells',f'{W:.0f} x {top+2.9:.0f} um = {W*(top+2.9):.0f} um2')
if __name__=='__main__': arr(int(sys.argv[1]))
