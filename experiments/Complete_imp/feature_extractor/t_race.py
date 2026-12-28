"""token ring of the P-wave memory over 24 clocks of 2 ms, driven through the real clock gates: does the token always move exactly one slot? Fine time steps. CLK2=1 = two-phase option.
usage: t_race.py corner:temp:wire_fF:seed ...     wire = extra capacitance on every clock line, seed 0 = no mismatch"""
import os,sys; os.environ.setdefault('TRIG','first'); A=sys.argv[1:]; sys.argv=['x']
from fxckt import *; from concurrent.futures import ThreadPoolExecutor
V=dict(tt=.879,ss=.83,ff=.974,sf=.879,fs=.879); IB=dict(tt=88.3,ss=92.4,ff=117.,sf=88.3,fs=88.3)
def one(a):
    co,tc,wf,seed=a.split(':'); v=V[co]; P_=2e-3; n=24; core=fxcore(dict(legs=15)).split('\n'); keep=[l for l in core if re.match(r'X(b1|b2|c4|c5|m\d|r\d|rz\d?|rn\d|ri\d|w\d|cw\d) ',l)]+[l for l in core if re.match(r'(\S*c?m[48]|\S*cw\d) (p1d|p2d|a\d) 0',l)]; keep=list(dict.fromkeys(keep)); ck=['p1','p1b','ck','p2b'] if CLK2 else ['ck','ckb']
    nets=[f'.ic v(s{k})={v if k==0 else 0} v(sb{k})={0 if k==0 else v} v(xr{k}.a)={v if k==1 else 0} v(xr{k}.b)={0 if k==1 else v} v(xr{k}.e)={v if k==1 else 0} v(xr{k}.f)={0 if k==0 else v} v(a{k})=.29' for k in range(10)]; ic=f'.ic v(c1q)=0 v(d)={v} v(ckb)={v} v(ck)=0 v(p1)={v} v(p1b)=0 v(p1d)={v} v(p2b)={v} v(p2d)=0 v(dz)=0 v(vb)=.29 v(pv)={v-.33}'
    pts=' '.join(f'{(i+.5)*P_:.7g} {v} {(i+.5)*P_+2e-4:.7g} 0 {(i+1)*P_-3e-4:.7g} 0 {(i+1)*P_-1e-4:.7g} {v}' for i in range(n))      # slow edges, as inside the delay cell
    body='\n'.join(keep)+'\nXdrv d c1q vdd fsmt'; cc=cells()
    if int(seed):      # threshold shift of every transistor (PDK mismatch), flat
        from chip import mismatch; S=[]; nm_=None
        for x in cc.split('\n'):
            if x.startswith('.subckt fdly'): nm_='skip'
            if nm_!='skip' and x[:1]!='*':
                if x.startswith('.subckt'): nm_=x.split()[1]
                S.append(f'.ends {nm_}' if x.strip()=='.ends' else x)
            if x.strip()=='.ends' and nm_=='skip': nm_=None
        q=mismatch('\n'.join(S+[x for x in body.split('\n') if x[:1]!='*' and x]),np.random.default_rng(int(seed)),skip=()); q=re.sub(r'(?m)^(X\S+ \S+) \S+ (.*)\nVX\S+ \S+ (\S+) (\S+)$',r'\1 \3 \2 delvto=\4',q)
    else: q=cc+'\n'+body
    d=run(f'race_{os.environ.get("STEP","")}{int(CLK2)}_{a.replace(":","_")}',f"""* race
{lib(co)}
{SLOW.replace('trtol=20','trtol='+os.environ.get('TRT','5'))}
.temp {tc}
{q}
Vdd vdd 0 {v}
I0 0 vb {IB[co]}p
{DIO}
Ve e0 0 .29
Vd d 0 pwl(0 {v} {pts})
{chr(10).join(f'Cw{x} {x} 0 {wf}f' for x in ck) if float(wf) else ''}
{ic}
{chr(10).join(nets)}
.tran {os.environ.get('STEP','20u')} {n*P_} 0 {os.environ.get('STEP','20u')} uic
.control
set num_threads=1
set wr_singlescale
run
wrdata @OUT@ v(ck) {' '.join(f'v(s{k})' for k in range(10))}
quit
.endc
.end
""",timeout=400); t=d[:,0]; ok=t[-1]>n*P_*.99; tok=[''.join(str(k) for k in range(10) if np.interp((i+1)*P_-1e-5,t,d[:,2+k])>v/2) or '-' for i in range(n) if (i+1)*P_<t[-1]]; want=[str((i+1)%10) for i in range(len(tok))]; return a,sum(x!=y for x,y in zip(tok,want)),' '.join(tok),ok,len(t)
if __name__=='__main__':
    bad=0
    for a,b,s,ok,n in ThreadPoolExecutor(int(os.environ.get('PAR','5'))).map(one,A): bad+=b>0; print('two phases' if CLK2 else 'old clock ',a,'OK' if not b and ok else f'{b} wrong of 24' if ok else 'NOT FINISHED',s if b else '',flush=True)
