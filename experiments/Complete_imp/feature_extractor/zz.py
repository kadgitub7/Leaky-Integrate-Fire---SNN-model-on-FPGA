from sc import *; src=open('e2e.py').read(); i=src.index('SV=['); S=eval(src[i+3:src.index('\n',i)]); print(S)
for tag in ('e2e_221_624_tt',):
    d=np.loadtxt(f"{os.environ['TEMP']}/clf2/{tag}.txt",skiprows=1); t=d[:,0]; C={q:d[:,1+j] for j,q in enumerate(S)}
    for q in ('v(xf.rm)','v(xf.pv)','v(vcm)','v(vb)','v(xf.rr)','v(xf.em)'):
        if q in C: print(tag,q,[round(float(np.interp(x,t,C[q]))*1e3,2) for x in (0,.001,.01,.05,.1,.2,.3,.45,.5)])
