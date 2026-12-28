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
def full(n):   # whole front end as drawn: both amplifiers, extractor, detector
    n=front(n) if False else n
    for f in ('fe9','fe2'): n=swap(n,f,lambda h:body(f,h))
    n=re.sub(r'v\((x[^)]+)\)(?==)',lambda q:f'v({ren(q[1])})',n); n=swap(n,'fxcore',lambda h:body('fxcore',h)); n=swap(n,'rpeak_detector_v9',lambda h:body('rpeak_detector_v9',h))
    return re.sub(r'v\((x(?:f|det)\.[^)]+)\)',lambda q:f"v({flat_('xf',flat_('xdet',q[1]))})",n)
