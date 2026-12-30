"""the whole classifier as drawn (cls15: devices as extracted, all wiring capacitance) put into the bench of clsfast.py, with the resistance of the long lines (rows, columns, layer-2 lines) as one resistor per line, computed from the drawing.
flat(n, cls_netlist_R=True); usage: sys_cls.py  prints the wiring table"""
import re,json,os,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import pex
CLS=os.environ.get('CLS','cls15')      # drawing in use
RS=dict(m1=.125,m2=.125,m3=.047)
def wires(extra=1.1):      # ohm of a line from the amplifier to the array: metal 2 stubs at both ends (0.32 um wide, to the middle of the connected devices), metal 3 line, vias; +10 % for corners
    q=json.load(open(f'{H}/{CLS}_nets.json')); W=lambda a:1.6 if a[0]=='r' else .4; R={}
    for a in q['taps']:
        if not re.fullmatch(r'r[np]\d|c\d+|h\d+|i\d|e\d',a): continue
        s=sum((x+y)/2/.32*RS['m2']+5 for k,x,y in q['m2'][a] if not(k[0]=='X' and a[0] in 'rh')); s+=(max(q['taps'][a])-min(q['taps'][a]))/W(a)*RS['m3']+7; s+=12 if a[0] in 'ce' else 3; R[a]=s*extra
    return R
def flat(n,R=True):
    tf={tuple(l.split()[1:3]):l.split()[-1] for l in n.split('\n') if re.match(r'X[cd]\S+ \S+ \S+ vdda cell ',l)}; assert len(tf)==1477
    a,b=n.split('\nXseq go en stb vdd09 vdda seq\n'); keep=[]; ins=False
    for l in a.split('\n'):
        if l.startswith('.subckt'): ins=True
        if ins or l[:1] in('.','*','') or l.startswith('Vm'): keep.append(l)
        if l.startswith('.ends'): ins=False
    L=[' '.join('0' if w=='vss' else w for w in l.split(' ')) for l in pex.sim(CLS).split('\n')[1:-1]]; mid={}
    for l in L:
        if 'g5v0d10v5' in l: w=l.split(); s,d=w[1],w[3]; m,r=(s,d) if s.startswith('a_') else (d,s); mid[m]=r
    assert len(mid)==1477,len(mid); W=wires() if R else {}; o=[]; k=0; arr=lambda w:w
    for l in L:
        w=l.split()
        if 'reram_cell' in l: k+=1; o.append(f'{w[0]} {w[1]} {w[2]} rram {tf.pop((mid[w[1]],w[2]))}'); continue
        if w[0][0]=='X' and 'g5v0' not in l and not ('res_xhigh' in l and re.search(r' r[np]\d ',l)):      # amplifier side of the line; array and row sense line stay on the plain name
            w=[w[0]]+[('es'+x[1:] if re.fullmatch(r'e\d',x) else x+'_d' if x in W and x[0]!='i' else x) for x in w[1:]]
        o.append(' '.join(w))
    assert not tf; E=[f'Rw_{a} {a} {a}_d {r:.2f}' for a,r in W.items() if a[0] not in 'ie']; keep=[re.sub(r'^Vm(\d) e\d es\d 0',lambda q:f"Rwe{q[1]} e{q[1]} ex{q[1]} {W.get('e'+q[1],.01):.2f}\nVm{q[1]} ex{q[1]} es{q[1]} 0",l) for l in keep]
    return '\n'.join(keep+o+E)+'\n'+b
if __name__=='__main__':
    R=wires()
    for p in 'rn rp c h e'.split(): q=[v for a,v in R.items() if re.fullmatch(p+r'\d+',a)]; print(p,len(q),'lines, ohm:',f'{min(q):.0f} to {max(q):.0f}, mean {sum(q)/len(q):.0f}')
