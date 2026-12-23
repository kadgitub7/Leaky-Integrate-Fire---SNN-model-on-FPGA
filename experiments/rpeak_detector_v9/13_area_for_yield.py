"""Detection yield when the offset-critical devices are enlarged (no extra current). 96 chips, all beats."""
import importlib; from model9 import *; y=importlib.import_module('11_yield_breakdown'); m=importlib.import_module('07_mismatch')
def sig(a9,a78,af,ah): # area multipliers: gate comparator, averager OTAs, followers, h/n OTAs
    s=m.ota(144,144); h=m.ota(100,80)/ah**.5; f=m.AN/12/af**.5
    return dict(oc=math.sqrt(s**2/a9+s**2/a78/2+2*f**2),on=h*2**.5,oh=h)
b=sig(1,1,1,1)
for nm,a in (('x2 comparator+followers, x4 averager, x4 h/n',(2,4,2,4)),('x4 all',(4,4,4,4))):
    q=sig(*a); print({k:round(v,2) for k,v in q.items()}); y.test(nm,lambda c:{**c,**{k:c[k]*q[k]/b[k] for k in q}})
