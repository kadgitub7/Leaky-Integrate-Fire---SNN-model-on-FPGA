"""extracted netlist of a block for ngspice: joins lines, removes the metal 4 - metal 3 capacitance that Magic counts under MIM plates (84.03 aF/um2; the capacitor model already contains it), lists couplings.
usage: pex.py name [net ...]   -> <name>_sim.spice ; load(name) for scripts"""
import re,sys,os
H=os.path.dirname(os.path.abspath(__file__)); K={'f':1.,'p':1e3,'n':1e6,'a':1e-3}
val=lambda v:float(v[:-1])*K[v[-1]] if v[-1] in K else float(v)*1e15
def load(name,d=None):
    L=open(f'{d or H}/{name}_pex.spice').read().replace('\n+',' ').split('\n'); S=next(l for l in L if l.startswith('.subckt')); dev=[l for l in L if l[:1]=='X']; C={}
    for l in L:
        if l[:1]=='C': w=l.split(); k=tuple(sorted(w[1:3])); C[k]=C.get(k,0)+val(w[3])
    for l in dev:
        if 'cap_mim' in l: w=l.split(); k=tuple(sorted(w[1:3])); p=dict(a.split('=') for a in w if '=' in a); C[k]=C.get(k,0)-.08403*float(p['w'])*float(p['l'])
    return S,dev,{k:v for k,v in C.items() if v>.001}
def sim(name,sub=None,cap=True,d=None):
    S,dev,C=load(name,d); w=S.split(); w[1]=sub or w[1]; F={}; o=[]
    for l in dev:      # form of the project's runner; equal parallel fingers as mult (their junctions, 0.29 um per side, are what the runner assumes)
        z=l.split(); p=dict(a.split('=') for a in z if '=' in a); t=[a for a in z if '=' not in a]
        if 'fet' in t[-1]:
            for q,x in (('ad',t[1]),('as',t[3])):      # contact areas beyond the 0.29 um of the runner: their junction as a fixed capacitance, zero-bias values (upper limit)
                e=float(p[q])-.29*float(p['w']); assert e>-.01-.02*float(p['w']) or 'g5v0' in l or t[1]==t[3],l      # shared contacts of the array: less junction than the runner assumes
                if e>.01 and x!=t[4]: n=t[5][14]=='n'; kk=tuple(sorted((x,t[4]))); C[kk]=C.get(kk,0)+e*(1.36 if n else .74)+2*e/float(p['w'])*.1
            k=(*(t[1:5] if t[1]<=t[3] else [t[3],t[2],t[1],t[4]]),t[5],p['w'],p['l']); F.setdefault(k,[]).append(t[0])
        else: o.append(l)
    o=[' '.join(w)]+[f"{v[0]} {' '.join(k[:5])} w={k[5]}u l={k[6]}u"+(f' mult={len(v)}' if len(v)>1 else '') for k,v in F.items()]+o
    if cap: o+=[f'Cw{i} {a} {b} {v:.4f}f' for i,((a,b),v) in enumerate(C.items())]
    return '\n'.join(o+['.ends'])
if __name__=='__main__':
    n=sys.argv[1]; S,dev,C=load(n); open(f'{H}/{n}_sim.spice','w').write(sim(n)+'\n'); print(S,len(dev),'devices',len(C),'couplings')
    for q in sys.argv[2:]: r=sorted(((v,a if b==q else b) for (a,b),v in C.items() if q in (a,b)),reverse=True); print(f'{q}: total {sum(v for v,_ in r):.1f} fF |',' '.join(f'{a} {v:.2f}' for v,a in r if v>.25))
