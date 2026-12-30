"""amplifier core of fe9 / fe2 open loop: mirror load choices. DC gain, unity-gain frequency, headroom, noise-relevant gm ratio. Main pair, load, tail as in the netlist; output held at its working level by a slow servo (1 GH / 1 F).
usage: t_amp.py corner:vdd:temp ...   loads: 'std' (v9) or type,W,L,series,parallel"""
import sys; J=sys.argv[1:]; sys.argv=['x']
import build10 as B,os; os.chdir(B.FXD)
sys.path.insert(0,os.path.join(B.FXD,'..','classifier_v2')); from sp import *; from fx import DIO; import numpy as np; from concurrent.futures import ThreadPoolExecutor as E
VO=dict(ss=.47,tt=.43,ff=.40,sf=.43,fs=.43); SW=.2      # output rests at vr; also checked SW higher (R peak)
P9=('pfet_01v8_lvt',5,40,2,4); S=dict(c1=('pfet_01v8_lvt',5,40,1,2,1),c2=('pfet_01v8_lvt',5,40,1,2,3),d1=P9+(1,),d3=('pfet_01v8_lvt',5,30,3,5,0),e1=('pfet_01v8_lvt',5,30,2,3,1))      # last: length of a low-threshold device on top of each input transistor, same gate (0 = none)
def one(a):
    co,vd,T,k,dv=a; ty,W,L,ns,mu,LN=S[k]; vo=VO[co]+dv; M=[]
    for n,o in (('A','x'),('B','out')):
        q=['vdd']+[f'{n}{i}' for i in range(ns-1)]+[o]; M+=[f'XL{n}{i} {q[i+1]} x {q[i]} vdd sky130_fd_pr__{ty} w={W}u l={L}u mult={mu}' for i in range(ns)]
    N='sky130_fd_pr__nfet_01v8'; net=f"""* amp
{lib(co)}
.option gmin=1e-16 reltol=1e-5 abstol=1e-16
.temp {T}
Vdd vdd 0 {vd}
I0 0 vb 95p
{DIO}
Vp ip 0 dc {VO[co]} ac 1
Xm1 {'y1' if LN else 'x'} ip tl 0 {N} w=6.66667u l=10u mult=9
Xm2 {'y2' if LN else 'out'} im tl 0 {N} w=6.66667u l=10u mult=9
{f'Xk1 x ip y1 0 {N}_lvt w=6.66667u l={LN}u mult=9' if LN else ''}
{f'Xk2 out im y2 0 {N}_lvt w=6.66667u l={LN}u mult=9' if LN else ''}
Xmt tl vb 0 0 {N} w=5.6u l=4u mult=4
{chr(10).join(M)}
Es sv 0 out r 1
Vr r 0 {vo}
Bs sg 0 V='{VO[co]}+20*v(sv)'
Ls sg im 1g
Cs im 0 1
Cl out 0 1p
.control
op
set wr_singlescale
wrdata @OUT@.op v(x) v(out) v(tl) i(vdd)
ac dec 20 .01 10k
set wr_singlescale
let g=abs(v(out))

wrdata @OUT@ g
quit
.endc
.end
"""
    nm=f'amp_{co}_{T}_{k}_{int(dv*1e3)}'; net=net.replace('@OUT@.op',f'{RUN}/{nm}.op'); d=run(nm,net,timeout=100); p=np.loadtxt(f'{RUN}/{nm}.op',ndmin=2)[0]; d=np.c_[d[:,:2],np.tile(p[1:],(len(d),1))]; f,g=d[:,0],d[:,1]; u=np.interp(0,-np.log(g),np.log(f)) if g.min()<1<g.max() else np.nan; return f"{co} {vd} {T}C out {'rest' if dv==0 else '+%.0f mV'%(dv*1e3):7s} {k:6s} gain {g[0]:8.0f}  unity {np.exp(u):7.0f} Hz | load Vsg {(vd-d[0,2])*1e3:.0f} mV, pair Vds {(d[0,2]-d[0,4])*1e3:.0f} mV, supply {-d[0,5]*1e9:.2f} nA"
if __name__=='__main__':
    q=[(c.split(':')[0],float(c.split(':')[1]),float(c.split(':')[2]),k,dv) for c in J for k in S for dv in (0,SW)]
    def g(a):
        try: return one(a)
        except Exception as e: return f'{a} ERR {str(e)[-90:]!r}'
    for x in E(5).map(g,q): print(x,flush=True)
