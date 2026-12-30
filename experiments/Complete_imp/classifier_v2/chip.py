"""Netlist generator for the whole classifier, SKY130 devices only.
Pins: f0..f7 (features, gates only), vref (0.30 V from the frontend, gate only), en (0 = powered off), stb (stores the decision), y0..y4 (one-hot result), vdda = 1.8 V."""
import os,numpy as np
from cells import *; from reram import *
from net import RON,GMIN
from data import RECT
PH,PL='sky130_fd_pr__pfet_01v8_hvt','sky130_fd_pr__pfet_01v8_lvt'
AVT={N:5.5e-3,NL:5.5e-3,P:7.4e-3,PH:5.5e-3,PL:1.1e-2,NH:1e-2}     # Vth mismatch sigma*sqrt(WL), V*um: larger than the PDK's base slopes for N and P so that oxide-thickness mismatch is covered; NH scaled with oxide thickness (assumed)
ROWS=['F1_rr_dev','F4_bi_L1','F2_rr_asym','F5_pwave','F6_width','F3_bi_L0','F7_slope','F8_rpeak']
SPAN=np.array([[.27,.42],[.27,.55],[.27,.53],[.28,.36],[.14,.46],[.27,.52],[.34,.52],[.14,.46]])   # frontend output range taken as -4..+4 sigma (interface_register.json)
CEN,GAIN=SPAN.mean(1),.15/((SPAN[:,1]-SPAN[:,0])/2); GEFF=GAIN*np.array([2 if i in RECT else 1 for i in range(8)])
VC=.3020                                         # VCM as delivered: the buffer adds a fixed 2 mV (301.6-302.2 mV over corners)
def feat_v(x):   # classifier input x -> frontend voltage; a rectified channel gets alternating signs, so both halves are exercised
    x=np.clip(np.array(x,float),-4,4)
    for i in RECT: x[:,i]=(x[:,i]+4)/2*np.where(np.arange(len(x))%2,1,-1)
    return CEN+x*(SPAN[:,1]-SPAN[:,0])/8
def sinkcell(): return '\n'.join(['.subckt sink col vcm out pb vdd']+[x.replace(' inp ',' col ').replace(' inn ',' vcm ') for x in ota('inp','g',wp=50,wn=8,wt=8,mult=4)]+[c('C','g','0',400),m('1','col','g','0','0',N,10,1,4),m('2','out','g','0','0',N,10,1,4),'.ends sink'])
def rect():   # half-wave rectifier: a neuron plus a second loop that takes up input current of the other sign just above VCM (its 3:2 input pair sets ~14 mV, so the two loops never fight)
    o=[' '.join({'g':'q','d1':'e1','tl':'tm','inp':'col','inn':'vcm'}.get(t,t) for t in x.split(' ')) for x in ota('inp','g')]; o=[x.replace('XTl','XTm').replace('XA','XA2').replace('XB','XB2').replace('XLA','XLA2').replace('XLB','XLB2') for x in o]; o[2]=o[2].replace('w=32u','w=21u')
    return '\n'.join(neuron('rect',rf=50000).split('\n')[:-1]+o+[c('Q','q','0',400),m('N','col','q','0','0',N,4,.5),'.ends rect'])
def channel(i):   # input conditioning of feature i: buffer, then inverting stages that give the row pair VCM -+ gain*(f - centre); offset-binary around VCM
    z=CEN[i]-VC; ctr=lambda n,node,G:[rq(n,node,'0',VC*50e3/(z*G))] if z>.001 else []
    L=[f'Xb{i} b{i} f{i} b{i} pb vdd buf']
    if i in RECT: G=2*GAIN[i]; L+=[rq(f'ra_{i}',f'b{i}',f'a{i}',50e3/G)]+ctr(f'rc_{i}',f'a{i}',G)+[f'Xh{i} a{i} vcm u{i} pb vdd rect',rq(f'rd_{i}',f'u{i}',f's{i}',25e3),rq(f're_{i}',f's{i}','0',50e3*VC/.158)]     # rn = VCM + 0.15 - 2*gain*|f - centre|; 8 mV added for the rectifier's fixed error
    else: G=GAIN[i]
    return L+[rq(f'r1_{i}',f'b{i}',f's{i}',50e3/G)]+ctr(f'r3_{i}',f's{i}',G)+[rq(f'r2_{i}',f's{i}',f'rn{i}',50e3),f'Xn{i} s{i} vcm rn{i} pb vdd rowdrv',rq(f'r4_{i}',f'rn{i}',f't{i}',50e3),rq(f'r5_{i}',f't{i}',f'rp{i}',50e3),f'Xp{i} t{i} vcm rp{i} pb vdd rowdrv']
def vcmbuf(): return '\n'.join(['.subckt vcmbuf ref out pb vdd']+[x.replace(' inp ',' ref ').replace(' inn ',' out ').replace(' g ',' out ') for x in ota('inp','g',wp=50,ln=8,wn=16,wt=16,mult=4)]+['.ends vcmbuf'])   # single stage: any load capacitance makes it more stable; VCM only drives gates
def biasgen(R=8.6e3): return '\n'.join(['.subckt biasgen pb nb vdd',m('N1','nb','nb','0','0',N,16,2),m('N2','pb','nb','s','0',N,64,2),r('S','s','0',R),m('P1','nb','pb','vdd','vdd',P,8,1),m('P2','pb','pb','vdd','vdd',P,8,1),c('B','pb','vdd',1000),
    m('U1','su','0','vdd','vdd',P,.42,8),m('U2','su','nb','0','0',N,8,.5),m('U3','pb','su','0','0',N,2,2),'.ends biasgen'])   # legs carry 4x the unit current (1.2 uA) so that everything on pb and nb wakes quickly
def nor(k,q,a):   # static NOR
    s=['vdd']+[f'y{k}{i}' for i in range(len(a)-1)]+[q]; return [m(f'X{k}{i}',s[i+1],x,s[i],'vdd',P,4,.15) for i,x in enumerate(a)]+[m(f'Y{k}{i}',q,x,'0','0',N,.5,.15) for i,x in enumerate(a)]
ORDER=(2,1,3,4,0)   # who is reported on a tie: V, S, F, Q, then N
def wta(old=False):   # Lazzaro competition (A, B, shared node c); the winner's share of the tail current is mirrored (L, M) and compared with 0.43 of the tail (S), so on a near-tie both are up; the NORs then let only the first of ORDER through: always exactly one output
    j=lambda p:' '.join(f'{p}{k}' for k in range(5))
    return '\n'.join([f".subckt wta {j('i')} {j('o')} pb nb vdd"]+sum([[m(f'D{k}',f'i{k}',f'i{k}','vdd','vdd',P,40,1),m(f'E{k}',f'n{k}',f'i{k}','vdd','vdd',P,20,1),m(f'A{k}',f'n{k}','c','0','0',NL,32,2),m(f'B{k}',f'q{k}',f'n{k}','c','0',NL,4,.5),
    m(f'L{k}',f'q{k}',f'q{k}','vdd','vdd',PL,4,1),m(f'M{k}',f'p{k}',f'q{k}','vdd','vdd',PL,4,1),m(f'S{k}',f'p{k}','nb','0','0',N,3.4,2),m(f'I{k}',f'u{k}',f'p{k}','vdd','vdd',P,2,.15),m(f'J{k}',f'u{k}',f'p{k}','0','0',N,1,.15),m(f'K{k}',f'w{k}',f'u{k}','vdd','vdd',P,2,.15),m(f'H{k}',f'w{k}',f'u{k}','0','0',N,1,.15)]
    +nor(k,f'o{k}',[f'u{k}']+[f'w{i}' for i in ORDER[:ORDER.index(k)]]) for k in range(5)],[])+[m('T','c','nb','0','0',N,8,2),'.ends wta'])
def latch(): return '\n'.join(['.subckt latch d stb q vdda',m('1','sb','stb','vdda','vdda',PH,1,.15),m('2','sb','stb','0','0',N,.5,.5),m('3','d','stb','x','0',N,2,.5),m('4','d','sb','x','vdda',PH,2,.15),m('5','xb','x','vdda','vdda',PH,3,.15),m('6','xb','x','0','0',N,.42,1),
    m('7','x2','xb','vdda','vdda',PH,1,.15),m('8','x2','xb','0','0',N,.5,.5),m('9','x2','sb','x','0',N,1,.5),m('10','x2','stb','x','vdda',PH,1,.15),m('11','q','xb','vdda','vdda',PH,2,.15),m('12','q','xb','0','0',N,1,.5),'.ends latch'])
def seq():   # one rising edge on 'go' (0.9 V logic is enough) -> en high for about 2.6 us with a store pulse just before the end; everything off otherwise
    inv=lambda n,a,q,wp=1,wn=.5,ln=.5:[m('P'+n,q,a,'vdda','vdda',PH,wp,.15),m('N'+n,q,a,'0','0',N,wn,ln)]
    gi='go' if os.environ.get('SEQ_OLD')=='1' else 'gc'; L=[] if gi=='go' else [m('Q0a','ga','go','vdd09','vdd09',PH,1,.15),m('Q0b','ga','go','0','0',N,.5,.5),m('Q0c','gc','ga','vdd09','vdd09',PH,1,.15),m('Q0d','gc','ga','0','0',N,.5,.5)]      # two inverters make the edge of go fast again: the drawn wire (about 0.48 pF) slows it to microseconds, and in the slow corner the edge detector then missed it (30 December, t_goload.py). SEQ_OLD=1: without them
    L+=[m('Q1','gb',gi,'vdd09','vdd09',PH,1,.15),m('Q2','gb',gi,'0','0',N,.5,.5),m('Q3','g1',gi,'0','0',NL,8,.5),m('Q4','g0','gb','0','0',NL,8,.5),m('Q5','g1','g0','vdda','vdda',PH,.42,1),m('Q6','g0','g1','vdda','vdda',PH,.42,1)]+inv('2','g1','g2',2,1)+[c('E','g2','e',200),r('E','e','0',100e3)]                      # 0.9 -> 1.8 V level shifter, edge detector (~20 ns pulse)
    L+=[m('S','rb','e','0','0',N,4,.5)]+inv('3','rb','run',2,1)+inv('4','run','rb',.42,.42,2)+[m('R','run','k3','0','0',N,8,.5)]   # set/reset latch
    L+=inv('5','rb','en',8,4)+[r('D1','run','d1',400e3),r('D2','d1','d1b',400e3),c('D1','d1b','0',5300)]                          # RC delay (poly x MIM)
    L+=inv('6','d1b','a1',1,1)+inv('7','a1','a2')+[r('D3','a2','d2',100e3),c('D2','d2','0',1300)]+inv('8','d2','k1')+inv('9','k1','k2')   # store pulse = a2 high and k2 not yet high
    L+=[m('A1','sb','a2','vdda','vdda',PH,1,.15),m('A2','sb','k1','vdda','vdda',PH,1,.15),m('A3','sb','a2','sx','0',N,1,.5),m('A4','sx','k1','0','0',N,1,.5)]+inv('B','sb','stb',4,2)
    L+=[r('D4','k2','d3',100e3),c('D3','d3','0',300)]+inv('C','d3','k4')+inv('D','k4','k3')                                          # reset after the store pulse has ended
    return '\n'.join(['.subckt seq go en stb vdd09 vdda']+L+['.ends seq'])
def subckts(): return '\n'.join([RRAM,driver(),driver('buf',wmp=12,wmn=2.5,cc=200,wt=6,rz=5000),neuron(),rect(),sinkcell(),vcmbuf(),biasgen(),wta(),latch(),seq(),
    '.subckt cell row col g Tf=3.3',m('a','row','g','mid','0',NH,3,.5),'Xr mid col rram Tf={Tf}','.ends cell'])
def tf(g): g=np.asarray(g,float); return Tf(g/(1-g*RON))
def core(gp,gn,g2,probe=False):
    """chip body; gp, gn: (9,64) and g2: (65,5) programmed 1T1R conductances [S]"""
    H=gp.shape[1]; L=['* power gate and references',m('PG','vdd','enb','vdda','vdda',PH,50,.15,20),m('EP','enb','en','vdda','vdda',PH,8,.15),m('EN','enb','en','0','0',N,.42,3),'Xbias pb nb vdd biasgen','Xvcm vref vcm pb vdd vcmbuf',c('vcm','vcm','0',4000)]
    L.append('* input conditioning: gate-input buffer, then two inverting stages give the row pair VCM -+ gain*(f - centre)')
    for i in range(8): L+=channel(i)
    L+=['* bias rows: 1.5*VCM, its mirror image, and the layer-2 bias row',rq('b1','rp8','t8',25e3),rq('b2','t8','0',50e3),'Xp8 t8 vcm rp8 pb vdd rowdrv',rq('b3','rp8','t9',50e3),rq('b4','t9','rn8',50e3),'Xn8 t9 vcm rn8 pb vdd rowdrv']
    L+=[f'Cr{a}{i} r{a}{i} 0 500f' for a in 'pn' for i in range(9)]+['* layer 1: 9 row pairs x %d columns'%H]
    # positive weight must pull current OUT of the column (output rises), so it sits on the row that falls with x
    for A,row in ((gp,'rn'),(gn,'rp')): L+=[f'Xc{row}{i}_{j} {row}{i} c{j} vdda cell Tf={tf(A[i,j]):.5f}' for i in range(9) for j in range(H)]
    for j in range(H): L+=[f'Xu{j} c{j} vcm h{j} pb vdd neuron',f'Cc{j} c{j} 0 100f',f'Ch{j} h{j} 0 100f']
    L.append('* layer 2: single positive array'); rows=[f'h{j}' for j in range(H)]+['rp8']
    L+=[f'Xd{j}_{k} {rows[j]} e{k} vdda cell Tf={tf(g2[j,k]):.5f}' for j in range(H+1) for k in range(5)]
    for k in range(5): L+=([f'Vm{k} e{k} es{k} 0'] if probe else [])+[f'Xs{k} e{"s" if probe else ""}{k} vcm i{k} pb vdd sink',f'Ce{k} e{k} 0 300f']
    return '\n'.join(L+['Xwta '+' '.join(f'i{k}' for k in range(5))+' '+' '.join(f'o{k}' for k in range(5))+' pb nb vdd wta']+[f'Xl{k} o{k} stb y{k} vdda latch' for k in range(5)])
def mismatch(net,rng,skip=('cell','latch')):
    """give every transistor its own random Vth shift (series gate source) by expanding each subcircuit instance into its own copy; resistors get 0.0347/sqrt(WL) spread"""
    subs={}; out=[]; cur=None; body=[]
    for ln in net.split('\n'):
        t=ln.split()
        if ln.startswith('.subckt'): cur=t[1]; subs[cur]=[ln]
        elif ln.startswith('.ends') and cur: subs[cur].append(ln); cur=None
        elif cur: subs[cur].append(ln)
        else: body.append(ln)
    par=lambda t,k:next(float(x.split('=')[1].rstrip('u')) for x in t if x.startswith(k+'='))
    def rnd(ln,tag):
        t=ln.split()
        if len(t)>6 and t[0][0]=='X' and t[5] in AVT:
            s=AVT[t[5]]/np.sqrt(par(t,'w')*par(t,'l')*(par(t,'mult') if 'mult=' in ln else 1)); g=t[2]; t[2]=f'{g}_{t[0]}'; return ' '.join(t)+f'\nV{t[0]} {t[2]} {g} {rng.normal(0,s):.6f}'
        if len(t)>5 and 'res_xhigh' in t[4]: l=par(t,'l'); return ' '.join(t[:5])+f' l={l*(1+rng.normal(0,.0347/np.sqrt(.69*l))):.4f}'
        return ln
    k=0
    for ln in body:
        t=ln.split()
        if t and t[0][0]=='X' and t[-1] in subs and t[-1] not in skip:
            k+=1; nm=f'{t[-1]}_{k}'; out+=[x if i in (0,len(subs[t[-1]])-1) and False else (x.replace('.subckt '+t[-1],'.subckt '+nm).replace('.ends '+t[-1],'.ends '+nm) if x[0]=='.' else rnd(x,nm)) for i,x in enumerate(subs[t[-1]])]; out.append(' '.join(t[:-1]+[nm]))
        else: out.append(rnd(ln,'') if t and t[0][0]=='X' and t[-1] not in subs else ln)
    return '\n'.join(sum([v for v in subs.values()],[])+out)
