import sys; sys.path.insert(0,'.')
from top9 import *
for a in sys.argv[1:]:
    tag,r=a.rsplit('_',1); r=int(r); o=pickle.load(open(os.path.join(RUN,a+'.pkl'),'rb')); t,v,ref=ecgseg(r,300.,3.2)
    print(a,'ref',ref.round(4),'fires',o['fires'].round(4),'err',final_err(o,ref,.5).round(2))
    for k in ('vb','vref','e','vth','ph','ew','q','h','w'): print('  ',k,[round(float(np.interp(x,o['t'],o[k])),3) for x in np.r_[.1,.3,.5,ref+.002]])
