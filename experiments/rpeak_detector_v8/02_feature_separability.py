"""How well does each causal, analog-realisable feature separate QRS from everything else?
For every beat: QRS = max feature in [-60,+40] ms; rival = max feature in the rest of the
interval back to (previous R + 200 ms) (T, P, noise). Reports beats where rival >= QRS,
and QRS size relative to the median of the previous 8 beats (what an adaptive threshold sees)."""
from rpk_common import *
from scipy.signal import butter, sosfilt
D = load_all()
def bp(x,lo,hi,n=1):
    if lo: x=sosfilt(butter(1,lo,'high',fs=FS,output='sos'),x-x[0])
    return sosfilt(butter(n,hi,'low',fs=FS,output='sos'),x) if hi else x
def dd(x): return np.r_[0,np.diff(x)]*FS*.01          # mV per 10 ms
F={'HPF1Hz amp':lambda x:abs(bp(x,1,40)), 'HPF5 amp':lambda x:abs(bp(x,5,40)),'BP 8-20':lambda x:abs(bp(x,8,20)),
   'slope LP40':lambda x:abs(dd(bp(x,0,40))),'slope LP25':lambda x:abs(dd(bp(x,0,25))),'slope LP15 2nd':lambda x:abs(dd(bp(x,0,15,2))),
   'slope25+0.3amp':lambda x:abs(dd(bp(x,0,25))+.3*bp(x,1,25))}
def feat(d,f,two):
    i=0 if d['leads'][0]=='MLII' else 1
    y=f(d['x'][i].astype(float))
    if two: y=y+f(d['x'][1-i].astype(float))
    return y
def ana(y,a):
    q=np.array([y[max(0,p-22):p+15].max() for p in a]); r=np.zeros(len(a))
    for n in range(1,len(a)):
        s,e=a[n-1]+72,a[n]-22
        r[n]=y[s:e].max() if e>s else 0
    return q,r
print('%-16s %-5s | rival>=QRS  >=.7QRS >=.5QRS | QRS<.5med8 <.35med8 <.25med8 | QRS p0.5 / rival p99.5 [abs]'%('feature','leads'))
def job(a):
    n,f,two=a; R=[];S=[];Q=[];V=[];per={}
    for d in D:
        q,r=ana(feat(d,f,two),d['ann']); med=np.array([np.median(q[max(0,k-8):k]) if k else q[0] for k in range(len(q))])
        R.append(r/q);S.append(q/med);Q.append(q);V.append(r); per[d['rec']]=((r>=.7*q).mean()*100,(q<.35*med).mean()*100)
    R,S,Q,V=map(np.concatenate,(R,S,Q,V))
    P=lambda c:100*c.mean()
    return '%-16s %-5s | %6.2f %6.2f %6.2f | %6.2f %6.2f %6.2f | %.3f / %.3f'%(n,'both' if two else 'MLII',P(R>=1),P(R>=.7),P(R>=.5),P(S<.5),P(S<.35),P(S<.25),np.percentile(Q,.5),np.percentile(V,99.5)),(n,two,per)
with ThreadPoolExecutor(6) as ex: out=list(ex.map(job,[(n,f,t) for n,f in F.items() for t in (0,1)]))
for o,_ in out: print(o)
for _,(n,t,per) in out:
    if n=='slope LP25': print(n,t,'worst rival>=.7:',[(k,round(v[0],1)) for k,v in sorted(per.items(),key=lambda z:-z[1][0])[:9]],'worst weak:',[(k,round(v[1],1)) for k,v in sorted(per.items(),key=lambda z:-z[1][1])[:7]])
