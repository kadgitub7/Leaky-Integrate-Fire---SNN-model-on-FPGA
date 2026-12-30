"""copy one drawing into another, mirrored or not (from assemble.py)"""
from genlay import U
def shift(M,o,mir,dx,dy):      # copy the drawing M into o
    f=(lambda x:round(dx*U)-x) if mir else (lambda x:round(dx*U)+x); e=round(dy*U)
    for ly,q in M.r.items(): o.r.setdefault(ly,[]).extend((min(f(a),f(c)),b+e,max(f(a),f(c)),d+e) for a,b,c,d in q)
