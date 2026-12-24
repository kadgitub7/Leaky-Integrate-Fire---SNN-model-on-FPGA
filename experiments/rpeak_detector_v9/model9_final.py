from model9 import *
F9={**P9,'fq':2.,'I0':40.,'Cf':1.95,'mg':16.}
if __name__=='__main__':
    UP=4; D=load_all(UP)
    for nm,p in (('v9',F9),):
        R=run9(D,p,UP); print(nm,'all',line(R)); L=float(np.median(np.concatenate([r[3] for r in R])))
        for s,S in (('DS1',DS1),('DS2',DS2)): print(nm,s,line([r for d,r in zip(D,R) if d['rec'] in S],L))
        w=sorted((round(float((abs(r[3]-L)<=1).mean()*100),1),d['rec']) for d,r in zip(D,R)); print('worst records within 1 ms',w[:8])
        for uv in (5.,10.,20.): print(nm,'noise %g uV'%uv,line(run9(D,p,UP,uv)))
