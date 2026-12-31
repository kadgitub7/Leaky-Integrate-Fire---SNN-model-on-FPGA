"""puts the extracted blocks (devices as drawn + wiring capacitance) into a system netlist. front(net): amplifiers and delay cells; cls(net): decision circuit and wiring of both ReRAM arrays"""
import re,os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import pex
CELL={'1.436':'fdly_d1','4.785':'fdly_d2','6.317':'fdly_d3','2.2199999999999998':'fdly_c1','0.3':'fdly_u1','0.15':'fdly_ds','0.1':'fdly_c2'}
def body(name,head):   # extracted body under the head of the schematic; ground is node 0 where the head has no vss pin
    b=pex.sim(name).split('\n')[1:]
    if 'vss' not in head.split(): b=[' '.join('0' if a=='vss' else a for a in l.split(' ')) for l in b]
    return '\n'.join([head]+b)
def swap(n,cell,new):
    q=re.search(r'(?ms)^\.subckt %s [^\n]*\n.*?^\.ends[^\n]*'%cell,n); assert q,cell; h=q[0].split('\n')[0]; return n[:q.start()]+new(h)+n[q.end():]
def ren(x):   # inner cells were flattened: xfe0.xip.mp -> xfe0.ip_mp
    return re.sub(r'^(xfe\d|xf\.x(?:ds|d\d|u1|c1|c2))\.x(\w+)\.(\w+)$',r'\1.\2_\3',x)
def front(n):
    for f in ('fe9','fe2'): n=swap(n,f,lambda h:body(f,h))
    n=swap(n,'fdly',lambda h:'\n'.join(body(c,f'.subckt {c} st q vb pv vdd') for c in dict.fromkeys(CELL.values())))
    n,k=re.subn(r'(?m)^(X\S+ .*) fdly cf=(\S+)$',lambda q:f'{q[1]} {CELL[q[2]]}',n); assert k==8,k
    return re.sub(r'v\((x[^)]+)\)(?==)',lambda q:f'v({ren(q[1])})',n)
def cls(n):
    n=swap(n,'wta',lambda h:body('wta',h)); g={}
    for a in ('xbar1','xbar2'):      # couplings row to column stay between the two lines; everything else goes to ground
        for (x,y),v in pex.load(a)[2].items():
            r=re.compile(r'(r[np]\d+|c\d+|h\d+|e\d)$'); X,Y=bool(r.match(x)),bool(r.match(y))
            if X and Y: g[x,y]=g.get((x,y),0)+v
            elif X or Y: q=x if X else y; g[q,'0']=g.get((q,'0'),0)+v
    n,k=re.subn(r'(?m)^(C(?:r[pn]|c|h|e)\d+ \S+ 0) (?:500|100|300)f$',r'* wiring estimate replaced: \1',n); print('estimates replaced:',k)
    return n.replace('\nXseq go',''.join(f'\nCxb{i} {a} {b} {v:.3f}f' for i,((a,b),v) in enumerate(g.items()))+'\nXseq go',1)
def flat_(p,x):   # xf.xd1.xb.k -> xf.d1_b_k: all inner cells of a flat block
    q=x.split('.'); return x if q[0]!=p or len(q)<3 else p+'.'+'_'.join([a[1:] for a in q[1:-1]]+[q[-1]])
def full(n):   # whole front end as drawn: both amplifiers, extractor, detector. The v10 netlist takes the second drawing (assemble.py), the old one the first
    new='rpeak_detector_v10' in n; K=dict(fe9='fe9_10',fe2='fe2_10',fxcore='fxcore12',rpeak_detector_v10='rpeak_detector_v10') if new else {a:a for a in('fe9','fe2','fxcore','rpeak_detector_v9')}
    n=swap(n,'fe9',lambda h:body(K['fe9'],h)); n=swap(n,'fe2',lambda h:body(K['fe2'],h)); n=re.sub(r'v\((x[^)]+)\)(?==)',lambda q:f'v({ren(q[1])})',n)
    legs=re.findall(r'(?m)^Xb2 pv pv vdd vdd .*mult=(\d+)',n) if new else None      # delay trim: the drawing has 13 legs and groups of 1, 2, 4, 8 with a pin each, 0 V = on
    for f in list(K)[2:]: n=swap(n,f,lambda h:body(K[f],h))
    if new:
        assert len(legs)==1 and 13<=int(legs[0])<=28,legs; t=int(legs[0])-13; h=re.search(r'(?m)^\.subckt fxcore [^\n]*',n)[0]; n=n.replace(h,h+' dt0 dt1 dt2 dt3',1)
        q=re.findall(r'(?m)^X\S+ .* fxcore$',n); assert len(q)==1,q; v=q[0].split()[h.split()[2:].index('vdd')+1]; p=' '.join('0' if t>>j&1 else v for j in range(4)); n=n.replace(q[0],q[0][:-6]+p+' fxcore',1); print('delay trim:',legs[0],'legs, pins dt0..3 =',p,flush=True)
    if new:      # wires of the connected core (assemble_core.py), estimate: 0.15 fF per um of routed length to ground
        import json; L=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'core15_nets.json')))['info']; M=dict(ecg0='ecg1',o1='ecg2',rs0='rs1',**{a:a for a in ['trig','go','vcm','vb','d_vref','d_vg']+[f'f{i}' for i in range(8)]}); T='\n'.join(f'Ccore_{x} {x} 0 {L[y]["length"]*.15:.1f}f' for x,y in M.items()); assert n.count('\n.tran ')==1; n=n.replace('\n.tran ','\n'+T+'\n.tran ',1); print('core wiring:',T.replace('\n',' | '),flush=True)
    return re.sub(r'v\((x(?:f|det)\.[^)]+)\)',lambda q:f"v({flat_('xf',flat_('xdet',q[1]))})",n)
