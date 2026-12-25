"""Transistor netlist of the switched-capacitor feature extractor. SKY130 devices only, 0.9 V supply, biased from the frontend's vb line (0.30 V = 32 pA per unit NFET 0.42/20).

Every difference feature is formed on one small capacitor: its top plate rests on the common level vcm while its bottom plate sits on the OLD value; then the top plate is
released and the bottom plate is moved to the NEW value, so the top plate shows vcm + new - old. No differential pair, no gain error beyond a capacitor ratio, no static current.

time    trig: busy rises -> top plates released, leads' hold capacitors stop following, bottoms move to the new value, P-wave memory frozen
        +ps   RR timer value taken, then timer restarted
        +14 ms  F7 top plate released          +69 ms  F7 bottom plate frozen          +83 ms  F6 frozen, 'go' to the classifier
        +end  busy falls: top plates back to vcm, old values updated ('upd' pulse), everything follows again
"""
from fx import *
def nm(n,d,g_,s,w,l,mult=1,b='0'): return m(n,d,g_,s,b,N,w,l,mult)
def pm(n,d,g_,s,w,l,mult=1): return m(n,d,g_,s,'vdd',P,w,l,mult)
def cap(n,a,b,pf): return c(n,a,b,pf*1000)
def cells(): return '\n'.join([
 '.subckt fi a y vdd',pm('p','y','a','vdd',1,.5),nm('n','y','a','0',.42,.5),'.ends',
 '.subckt fnor a b y vdd',pm('p','k','a','vdd',2,.5),pm('q','y','b','k',2,.5),nm('n','y','a','0',.42,.5),nm('o','y','b','0',.42,.5),'.ends',
 '.subckt fnand a b y vdd',pm('p','y','a','vdd',1,.5),pm('q','y','b','vdd',1,.5),nm('n','y','a','k',.84,.5),nm('o','k','b','0',.84,.5),'.ends',
 '.subckt fsmt a y vdd',pm('1','k','a','vdd',2,.5),pm('2','y','a','k',2,.5),m('3','0','y','k','vdd',P,1,.5),nm('4','j','a','0',.5,.5),nm('5','y','a','j',.5,.5),nm('6','vdd','y','j',.5,.5),'.ends',
 '* pass switch, on while s = 1',
 '.subckt fsw a y s sb vdd',nm('n','y','s','a',.42,.5),m('p','y','sb','a','vdd',P,.42,.5),'.ends',
 '* wide pass switch under the floating plates: must hold the bottom plate still during the 2.4 us in which the classifier wakes up',
 '.subckt fswb a y s sb vdd',nm('n','y','s','a',4,.5),m('p','y','sb','a','vdd',P,4,.5),'.ends',
 '* T switch for capacitors that hold from beat to beat: the middle node is parked at vcm while off, so the held node sees no drain voltage',
 '.subckt ftsw a y s sb vcm vdd','Xa a k s sb vdd fsw','Xb k y s sb vdd fsw',nm('c','k','sb','vcm',.42,.5),'.ends',
 '* reset switch of a top plate: always at vcm, so its charge is the same for every beat',
 '.subckt frs a s vcm',nm('n','a','s','vcm',.42,.5),'.ends',
 '* delay cell: capacitor charged by one unit current until it reaches the gate voltage at which a unit NFET carries the same current (= vb): t = C vb / I. its source is two devices of twice the length: same current, half the mismatch',
 '.subckt fdly st q vb pv vdd cf=1',nm('r','x','sb','0',.42,.5),'Xi st sb vdd fi',pm('s','x','pv','vdd',.42,40,2),"Xc x 0 sky130_fd_pr__cap_mim_m3_1 w={sqrt(cf*500)} l={sqrt(cf*500)}",
     nm('k','d','x','0',.42,20),pm('l','d','pv','vdd',.42,20),'Xb d q vdd fsmt','.ends',
 '* D flip-flop (two pass-gate latches), rising edge of c',
 '.subckt fdff d q qb c cb vdd','X1 d a cb c vdd fsw','X2 a b vdd fi','X3 b e vdd fi','X4 e a c cb vdd fsw','X5 b f c cb vdd fsw','X6 f q vdd fi','X7 q qb vdd fi','X8 qb f cb c vdd fsw','.ends'])
P0=dict(chp=6,lhp=65,ct=6,cm=1,cd=1,ce=30,cr=61.5,ch=8,cs=4,c6=2,trs=.15,t14=1.436,t55=5.64,t14b=1.436,tpost=.15,tupd=.3,tck=1.16,legs=16,wf=1.7)
def buf_(l,inp,p): # high-pass and follower of one lead
    s=f'{l}'; return ['* ---- lead %s: high-pass (10 pF into a unity OTA of ~2 pA, ~0.5 Hz, slew-limited so that beats hardly move it), follower in its own p-well'%s,
     cap(f'h{s}',inp,f'h{s}',p['chp']),nm(f'ha{s}',f'hx{s}','vh',f'ht{s}',5,20),nm(f'hb{s}',f'h{s}',f'h{s}',f'ht{s}',5,20),pm(f'hc{s}',f'hx{s}',f'hx{s}','vdd',5,4,4),pm(f'hd{s}',f'h{s}',f'hx{s}','vdd',5,4,4),
     nm(f'he{s}',f'ht{s}','vb',f'hu{s}',.42,p['lhp']),nm(f'hf{s}',f'hu{s}','vb',f'hv{s}',.42,p['lhp']),nm(f'hg{s}',f'hv{s}','vb','0',.42,p['lhp']),
     nm(f'f{s}','vdd',f'h{s}',f'e{s}',6.25,.5,8,b=f'e{s}'),nm(f'g{s}',f'e{s}','vb','0',p['wf'],4)]
def fxcore(p={}):
    p={**P0,**p}; L=['.subckt fxcore ecg0 ecg1 trig go f0 f1 f2 f3 f4 f5 f6 f7 vcm vb vdd en','* ---- bias: PFET line, level vh of both high-passes, common level vcm = replica of the followers',
     nm('b1','pv','vb','0',.42,80,16),pm('b2','pv','pv','vdd',.42,80,int(p['legs'])),pm('b3','vh','pv','vdd',.42,20)]   # b1, b2: large, because every delay and the interval timer follow this one mirror; legs = delay trim. Long devices in parallel, no series stacks: stacks do not scale in the model
    q=['vh']+[f'v{i}' for i in range(4)]+['0']; L+=[nm(f'bv{i}',q[i],'vh',q[i+1],.42,99) for i in range(5)]+[cap('bv','vh','0',5)]
    L+=[nm('br','vdd','vh','vcm',6.25,.5,8,b='vcm'),nm('bs','vcm','vb','0',p['wf'],4),cap('bc','vcm','0',50)]
    L+=buf_(0,'ecg0',p)+buf_(1,'ecg1',p)
    L+=['* ---- control: busy latch and delay chain; idle = not busy (tops); bd = busy a little later (bottoms), in both directions',
        'Xk1 trig busy busyb vdd fnor','Xk2 rst busyb busy vdd fnor',cap('ka','busy','0',.03),cap('kb','busyb','0',.03),'Xk3 busyb bz vdd fi','Xk4 bz idle vdd fi','Xk5 idle k3 vdd fi',cap('k6','k3','0',.1),'Xk7 k3 bdb vdd fi',cap('k8','bdb','0',.1),'Xk9 bdb bd vdd fi']
    D=lambda n,a,q_,cf:f'X{n} {a} {q_} vb pv vdd fdly cf={cf}'
    L+=[D('ds','bd','qs',p['trs']),D('d1','busy','q14',p['t14']),D('d2','q14','q69',p['t55']),D('d3','q69','q83',p['t14b']),D('d4','q83','rst',p['tpost'])]
    L+=['Xq1 q14 q14b vdd fi','Xq2 q69 q69b vdd fi','Xq3 q83 q83b vdd fi','Xq4 q14b q14d vdd fi','Xq5 q69b q69d vdd fi','Xq6 q83b q83d vdd fi',cap('cq6','q83d','0',.2),'Xq7 q83d gob vdd fi','Xq8 gob go vdd fi']
    L+=['* RR sample pulse ps = bd and not qs; timer reset pr = qs and busy and not q14','Xp1 qs qsb vdd fi','Xp2 bd qsb psb vdd fnand','Xp3 psb ps vdd fi','Xp4 qs busy qn vdd fnand','Xp5 qn q14 pr vdd fnor',
        '* after busy has fallen: update pulse upd (old value takes the new one), then trk (holds follow the ECG again)',D('u1','bdb','qu',p['tupd']),'Xu2 qu bd upd vdd fnor','Xu3 upd updb vdd fi','Xu4 qu bdb trkb vdd fnand','Xu5 trkb trk vdd fi']
    L+=['* ---- RR timer: a third of the unit current (11 pA) into 61.5 pF, sampled on rr',pm('t1','rm','pv','vdd',.42,60),cap('tr','rm','0',p['cr']),nm('t2','rm','pr','0',.42,4),'Xt3 rm rr ps psb vcm vdd ftsw',cap('th','rr','0',p['ch'])]
    L+=['* F2 = this interval - the last one: the old value is still on rr when the top plate is released',cap('t4','f2','rr',p['cd']),'Xt5 f2 idle vcm frs',
        '* F1 = this interval - running average on em; the same capacitor then carries 1/(1+ce/cd) of the difference into the average',cap('t6','f0','b1',p['cd']*2),'Xt7 f0 idle vcm frs','Xt8 b1 rr bd bdb vdd fswb','Xt9 b1 em bdb bd vcm vdd ftsw',cap('te','em','0',p['ce'])]
    for l,(f,h) in enumerate((('f5','f7'),('f1','g1'))):
        L+=['* lead %d: hold capacitor (%s), difference to the last beat (%s)'%(l,h,f),f'Xl{l}1 e{l} {h} trk trkb vdd fsw',cap(f'l{l}2',h,'0',p['ct']),f'Xl{l}3 {h} m{l} upd updb vcm vdd ftsw',cap(f'l{l}4',f'm{l}','0',p['cm']),
            cap(f'l{l}5',f,f'b{l+2}',p['cd']),f'Xl{l}6 {f} idle vcm frs',f'Xl{l}7 b{l+2} {h} bd bdb vdd fsw',nm(f'en{l}',f'b{l+2}','en',h,.42,.5),f'Xl{l}8 b{l+2} m{l} bdb bd vcm vdd ftsw']
    L+=['* F6: follows until +83 ms. F7: top released at +14 ms, bottom frozen at +69 ms -> vcm + e(69) - e(14)','X61 e0 f4 q83b q83d vdd fsw',cap('62','f4','0',p['c6']),
        'X71 e0 h7 q69b q69d vdd fsw',cap('72','h7','0',p['c6']),cap('73','f6','h7',p['cd']),'X74 f6 q14b vcm frs']
    L+=['* devices en0/en1 above: gates on the classifier 1.8 V enable, they hold the bottom plates of F3/F4 firmly while the classifier wakes up (a 0.9 V switch hardly conducts at 0.5-0.6 V, where tall R waves sit)','* ---- P-wave memory: ten capacitors written in turn every ~24 ms; slot p-9 is the baseline, slot p-6 the P wave (R-131 ms on average)','* clock: two delay cells in a loop, high for ~1 ms and low for the rest of the period, held low while busy',
        'Xc3 ck2q bd ckr vdd fnor',D('c1','ckr','c1q',p['tck']*2-.1),D('c2','c1q','ck2q',.1),'Xc4 c1q ckb vdd fi','Xc5 ckb ck vdd fi']
    n=10; L+=[f'Xr{k} {"dz" if k==0 else f"s{k-1}"} s{k} sb{k} ck ckb vdd fdff' for k in range(n)]
    L+=['* self-starting one-hot ring: a new token enters only when slots 0..8 are all empty',pm('rz','dz','pv','vdd',.42,20)]+[nm(f'rz{k}','dz',f's{k}','0',.42,.5) for k in range(n-1)]
    L+=['* read gates: closed only while the clock is low, so two slots are never joined through a read line when the token moves on']+sum([[f'Xrn{k} s{k} ckb qb{k}r vdd fnand',f'Xri{k} qb{k}r q{k}r vdd fi'] for k in range(n)],[])
    for k in range(n): L+=[f'Xw{k} e0 a{k} s{k} sb{k} vdd fsw',cap(f'cw{k}',f'a{k}','0',p['cs']),f'Xv{k} a{k} lb q{(k-1)%n}r qb{(k-1)%n}r vdd fsw',f'Xx{k} a{k} la q{(k+6)%n}r qb{(k+6)%n}r vdd fswb']
    L+=['* F5: top released at the trigger, bottom moves from the baseline slot to the P-wave slot',cap('55','f3','b5',p['cd']*2),'X56 f3 idle vcm frs','X57 b5 lb bdb bd vdd fsw','X58 b5 la bd bdb vdd fswb','.ends fxcore']
    return '\n'.join(L)
