"""All-transistor runs against mixed-signal runs on the same input: every FIRE, including re-triggers."""
import pickle; from model9 import *
for r in (113,208,111):
    a,b=[pickle.load(open(os.path.join(CACHE,'v9_%s_%d.pkl'%(k,r)),'rb')) for k in ('ft','co')]; fa,fb=[x['fires'][x['fires']>.3] for x in (a,b)]
    print(r,'all-transistor',fa.round(4).tolist(),'| mixed',fb.round(4).tolist(),'| max diff %.2f ms'%(abs(fa-fb).max()*1e3) if len(fa)==len(fb) else '| COUNT DIFFERS','| P %.0f / %.0f pW'%(a['pW'],b['pW']))
