"""wiring on the storage nodes of a block: total, and the worst neighbours. usage: coup.py block net=pF ..."""
import sys,pex
S,dev,C=pex.load(sys.argv[1]); 
for a in sys.argv[2:]:
    q,cp=a.split('='); r=sorted(((v,x if y==q else y) for (x,y),v in C.items() if q in (x,y)),reverse=True); tot=sum(v for v,_ in r); st=sum(v for v,x in r if x in('vss','vdd')); cp=float(cp)*1000
    print(f'{q:4s} {cp:7.0f} fF drawn, wiring {tot:6.1f} fF = {tot/cp*100:5.1f} % (ground/supply {st:5.1f}) | other nets:',' '.join(f'{x} {v:.1f}' for v,x in r if x not in('vss','vdd'))[:170])
