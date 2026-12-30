"""wiring load of the feature capacitors and delay nodes: first drawing (fxcore) against the assembly (fxcore10). usage: cmpwire.py"""
import pex; N='f0 f1 f2 f3 f4 f5 f6 f7 b1 b2 b3 b5 h7 m0 m1 g1 rr'.split(); D=[k+'_x' for k in('ds','d1','d2','d3','d4','u1','c1','c2')]
def tot(n):
    S,dev,C=pex.load(n); T={}; mim={}
    for (a,b),v in C.items():
        for x,y in ((a,b),(b,a)): T.setdefault(x,{}); T[x][y]=T[x].get(y,0)+v
    for l in dev:
        if 'cap_mim' in l:
            w=l.split(); p=dict(q.split('=') for q in w if '=' in q); c=2*float(p['w'])*float(p['l'])+.38*(float(p['w'])+float(p['l']))
            for x in w[1:3]: mim[x]=mim.get(x,0)+c*float(p.get('m',1))
    return T,mim
A,B=tot('fxcore'),tot('fxcore10')
for n in N+D:
    o=[]
    for T,m in (A,B):
        t=T.get(n,{}); s=sum(t.values()); big=sorted(((v,k) for k,v in t.items() if k not in('vss','vdd','vcm')),reverse=True)[:3]; o.append(f'{s:6.1f} fF of {m.get(n,0):7.0f} ({100*s/max(m.get(n,0),1):4.1f} %) '+' '.join(f'{k} {v:.1f}' for v,k in big))
    print(f'{n:5s} first {o[0]:75s} | now {o[1]}')
