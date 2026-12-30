"""the front end in the slow and fast corners, transistor level. Every corner gets the supply its own converter delivers and the bias its own reference delivers at the chosen trim code; the typical corner is run the same way as a control.
1. ref   : bias line of the real reference (iref9) at the corner's supply and trim code -> equivalent ideal current
2. quiet : whole front end, no heart beat, until settled; every node voltage is kept
3. run   : start value = settled value of this corner + what the last beats left (model value minus typical settled value)
usage: corner.py prep corner | corner.py run corner record t0 T        (TRIG=first; env LEGS overrides the delay trim, NOTRIM=1 = typical trim everywhere, TEMPC=temperature with the trim of 37 C; without it every corner, the fast one too, runs at 37 C)"""
import os,sys; os.environ.setdefault('TRIG','first')
A=sys.argv[1:]; sys.argv=['x']
from e2e import *; import e2e,det,sp
from halver import conv; from t_ref import lib2
C0=dict(tt=(.879,'0001',15,1.80),ss=(.830,'1001',13,1.71),ff=(.974,'0010',24,1.98),sf=(.871,'0010',18,1.80),fs=(.885,'0101',15,1.80))      # code nearest to 95 pA at the real supply (t_code2.py): 8, 9, 4; cross corners sf 4 and fs 10, supply from t_conv.py (log10/conv10_sf.txt, conv10_fs.txt), delay legs from a first run (17 and 16 legs gave 111.9 and 128.7 ms). supply, trim pins b0 b1 b2 b3 (1 = leg on), delay legs, converter input
CZ=dict(tt=-2.5e-3,ss=-14.8e-3,ff=-.3e-3)      # level above vref that the comparator stores when it zeroes itself after a beat, measured in the *_az runs
NT=os.environ.get('NOTRIM')=='1'
def cond(co): v,c,l,vi=C0[co]; return (v,'0001',15,vi) if NT else (v,c,int(os.environ.get('LEGS',l)),vi)
V10=os.environ.get('V10')=='1'      # new detector, amplifier loads and sampling switches (experiments/rpeak_detector_v10)
if V10: sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','rpeak_detector_v10')); import build10; CZ.update(tt=3.5e-3,sf=3.5e-3,fs=3.5e-3,ss=0.,ff=float(os.environ.get('CZFF','4'))*1e-3)
def sw10(n):      # PFET of the small sampling switch: low threshold, 0.42/1 (t_sw.py)
    a='Xp y sb a vdd sky130_fd_pr__pfet_01v8 w=0.42u l=0.5u'; k=re.search(r'(?ms)^\.subckt fsw .*?^\.ends',n); assert a in k[0]; n=n[:k.start()]+k[0].replace(a,'Xp y sb a vdd sky130_fd_pr__pfet_01v8_lvt w=0.42u l=1u')+'\n'+k[0].replace('.subckt fsw ','.subckt fsws ')+n[k.end():]; f=re.search(r'(?ms)^\.subckt fdff .*?^\.ends',n); return n[:f.start()]+re.sub(r'(?m) fsw$',' fsws',f[0])+n[f.end():]      # the flip-flops of the token ring keep the standard switch (full logic swing: a low-threshold PFET would leak)
MM=os.environ.get('MM'); TC=float(os.environ.get('TEMPC','37')); TG=('_nt' if NT else '')+('_v10' if V10 else '')+(f'_t{TC:g}' if TC!=37 else '')+(f'_mm{MM}' if MM else ''); RUNF=os.environ['TEMP'].replace('\\','/')+'/clf2/'; F=lambda co:f'results/corner_{co}{TG}.npz'
def ref(co):
    v,c,_,_=cond(co); L=f"X1 vb su {' '.join('0' if q=='1' else 'v9' for q in c)} v9 0 iref9\n{DIO}\n"
    d=run('cref'+co+TG,f"* ref\n{lib2(co)}\n.option gmin=1e-16 reltol=1e-3 abstol=1e-14 vntol=1e-6 chgtol=1e-16 trtol=7 itl1=500 itl4=200 method=gear klu cshunt=1e-15\n.temp {TC:g}\n{conv.iref()}\nVs v9 0 pwl(0 0 10m {v})\n{L}.tran 5m 6 0 20m uic\n.control\nset wr_singlescale\nrun\nwrdata @OUT@ v(vb)\nquit\n.endc\n.end\n",full=False,timeout=900); vb=d[-1,1]
    e=run('crefi'+co+TG,f"* i\n{lib(co)}\n.option gmin=1e-16 abstol=1e-15 reltol=1e-5\n.temp {TC:g}\nVb vb 0 {vb}\n{DIO}\n.control\nset wr_singlescale\nop\nwrdata @OUT@ i(vb)\nquit\n.endc\n.end\n",full=False,timeout=300); return vb,-np.atleast_2d(e)[0,1]*1e12
def ics_(t): return {a.lower():float(b) for l in re.findall(r'(?m)^\.ic (.*)$',t) for a,b in re.findall(r'v\(([^)]+)\)\s*=\s*(\S+)',l)}
def base(co,k,t0,T,I):
    v,_,legs,_=cond(co); n,r,lab,idx=front_net(k,t0,T,co,TC,v,dict(legs=legs)); a='I0 0 vb 95p'; assert n.count(a)==1; n=sw10(build10.patch(n)) if V10 else n; return n.replace(a,f'I0 0 vb {I:.2f}p'),r,lab,idx
def quiet(co,I,T=.6):
    s1,s2,s3=e2e.ecg,e2e.init,det.state; e2e.ecg=lambda k,t0,T,l:(np.array([0,T+1.]),np.zeros(2)); e2e.init=lambda k,t0:dict(rr=.14,em=.14,m0=0.,m1=0.,rm=.1,e0=0.,e1=0.); z0=dict(s3('221',624.06)); det.state=lambda k,t0:{a:(z0[a] if a in('S','since') else 0. if a!='hold' else 250.) for a in z0}
    try: n,*_=base(co,'221',624.0603,T,I)
    finally: e2e.ecg,e2e.init,det.state=s1,s2,s3
    # no stray trigger, one forced at 0.3 s: the memories then hold this corner's own quiet levels
    n=re.sub(r"(?m)^Bd[34] .*$",'',n); n=re.sub(r"(?m)^(Bd[12]) (\S+) 0 I=.*$",lambda m_:f"{m_[1]} {m_[2]} 0 I='1e-3*v({m_[2]})*(time<.299||time>.303 ? 1 : 0)'",n); n=n.replace('\n.tran',f"\nBfq trig 0 I='1e-2*(v(trig)-v(vdd))*(time>.3&&time<.302 ? 1 : 0)'\n.tran",1)
    if MM: import mmfe; n=mmfe.uniq(n,int(MM))      # the settled state of this very chip
    v=cond(co)[0]; f=RUNF+f'quiet_{co}{TG}.ic'; os.path.exists(f) and os.remove(f); n=re.sub(r'(?s)\.control.*?\.endc',f'.control\nset num_threads=1\nset wr_singlescale\nrun\nwrdata @OUT@ v(trig) v(ecg0) v(o1) v(vcm) v(xf.vh) v(xf.e0) v(xfe0.vr) v(d_e) v(d_vth) v(xf.rm) v(go) v(xf.m0)\nwrnodev {f}\nquit\n.endc',n); d=runt(f'quiet_{co}{TG}',n,T,timeout=5000)
    print(co,'quiet run, mV (trig ecg0 ecg2 vcm vh e0 vr det.e det.vth timer go m0):'); [print('   %.2f s'%q,[round(float(np.interp(q,d[:,0],d[:,j]))*1e3,1) for j in range(1,13)]) for q in (.05,.1,.2,.29,.4,.45,.5,T*.999)]; print('   triggers during the quiet run:',int(((d[1:,1]>.4)&(d[:-1,1]<=.4)).sum()),flush=True); t=d[:,0]; at=lambda j,x:np.interp(x,t,d[:,j]); g=t[1:][(d[1:,11]>v/2)&(d[:-1,11]<=v/2)&(t[1:]>.3)]; sl=(at(10,T*.999)-at(10,.5))/(T*.999-.5); print('   timer %.4f V/s, capture ends %.2f ms after the trigger'%(sl,(g[0]-.3)*1e3 if len(g) else np.nan),flush=True); return ics_(open(f).read()),sl
def prep(co):
    w=time.time(); vb,I=ref(co) if not MM else (lambda z:(float(z['vb']),float(z['I'])))(np.load(F(co).replace(f'_mm{MM}',''))); print(co,cond(co),f'bias line {vb*1e3:.1f} mV = {I:.1f} pA',flush=True); q,sl=quiet(co,I); np.savez(F(co),vb=vb,I=I,n=np.array(list(q)),v=np.array(list(q.values())),sl=sl); print(co,len(q),'nodes',f'{time.time()-w:.0f} s',flush=True)
def go(co,k,t0,T):
    t0=(round(t0*FU)+1e-4)/FU; v=cond(co)[0]; L=lambda f:(lambda z:(float(z['I']),dict(zip(z['n'].tolist(),z['v'].tolist())),float(z['sl'])))(np.load(f)); I,Qc,sc_=L(F(co)); Qc=build10.winmap(Qc) if V10 else Qc; _,Qt,st_=L('results/corner_tt.npz')
    n,r,lab,idx=base(co,k,t0,T,I); a=ics_(n); vt=C0['tt'][0]
    e2=e2e.front_net(k,t0,T,'tt',37,vt,dict(legs=15))[0]; at=ics_(e2); o={}      # the same window, typical: dynamic part = start value - settled value
    for x,q in Qc.items():
        if '#' in x or x in('vrf',): continue
        if x in at and x in Qt:
            u=at[x]
            if x in ('xf.rr','xf.em','xf.b1','xf.rm'): o[x]=u*sc_/st_; continue
            o[x]=(v if u>vt*.97 else 0. if abs(u)<1e-9 else q+(u-Qt[x])) if not x.startswith(('ep','en')) else u
        else: o[x]=q
    for x in a: o.setdefault(x,a[x])
    o['d_cz']=Qc['d_vref']+CZ[co]      # auto-zero level of the slope comparator: refreshed after every beat on the chip, never in the quiet run; wrong start value = late first trigger
    for j in range(10):      # flip-flops of the token ring: inner nodes that belong to the token position of this window (clock low), not to the quiet run's
        p=o['xf.dz'] if j==0 else o[f'xf.s{j-1}']; p=v if p>v/2 else 0.; q=v if o[f'xf.s{j}']>v/2 else 0.; o.update({f'xf.xr{j}.a':p,f'xf.xr{j}.b':v-p,f'xf.xr{j}.e':p,f'xf.xr{j}.f':v-q,f'xf.sb{j}':v-q,f'xf.qb{j}r':v-q,f'xf.q{j}r':q})
    o.update(vdd=v,vd1=v,vdf=v,vdt=v,trig=0.,go=0.); i=n.index('\n.ic'); n='\n'.join(l for l in n.split('\n') if not l.startswith('.ic')); ln='\n'.join('.ic '+' '.join(f'v({b})={c:.6g}' for b,c in list(o.items())[j:j+12]) for j in range(0,len(o),12)); n=n.replace('\n.tran ','\n'+ln+'\n.tran ',1)
    s=f'Vrf vrf 0 {Qc["xfe0.vr"]:.5f}'; assert FORCE in n; n=n.replace(FORCE,s); dv=Qc['d_e0']-Qt['d_e0']; n=re.sub(r"(Bd[34] d_(?:ph|vth) 0 I='.*?-)([\d.]+)\)",lambda m_:f'{m_[1]}{float(m_[2])+dv:.5f})',n)
    if os.environ.get('PEX') in ('1','2'): sys.path.insert(0,'../layout'); import sys_pex; n=(sys_pex.front if os.environ['PEX']=='1' else sys_pex.full)(n)      # amplifiers and delay cells as drawn, with wiring
    if os.environ.get('MET'): n=re.sub(r'method=\w+','method='+os.environ['MET'],n)
    if MM: import mmfe; n=mmfe.uniq(n,int(MM))      # one chip with its own threshold shift in every transistor
    XT=['d_cz','d_vref','d_sp']+[f'xf.s{j}' for j in range(10)]; n=re.sub(r'(?m)^(wrdata .*)$',lambda q:q[1]+' '+' '.join(f'v({x})' for x in XT),n)      # after the usual columns: auto-zero level, slope, token
    w_=re.search(r'(?m)^wrdata \S+ (.*)$',n)[1].split(); n=n.replace('\n.control\n','\n.save '+' '.join(dict.fromkeys(w_))+'\n.control\n',1)      # keep only what is written: a quarter of the memory
    tag=f'cor_{k}_{t0:.0f}_{co}{TG}'+os.environ.get('TAG',''); w=time.time(); d=runt(tag,n,T,timeout=5*3600); t=d[:,0]; C={q:d[:,j+1] for j,q in enumerate(SV)}; up=lambda x,l:t[1:][(x[1:]>l)&(x[:-1]<=l)&(t[1:]>.05)]; g_=up(C['v(go)'],v/2); tr=up(C['v(trig)'],v/2); st={q:np.array([np.interp(x+2e-5,t,C[q]) for x in g_]) for q in SV}; pw=[-np.trapezoid(C[q],t)/t[-1]*v*1e9 for q in ('i(vdd)','i(vd1)','i(vdf)','i(vdt)')]
    np.savez(f'{R_}/{tag}.npz',r=r,lab=lab,idx=idx,go=g_,rec=int(k),t0=t0,pw=pw,fires=tr,**st); X=np.stack([st[f'v(f{i})']-st['v(vcm)'] for i in range(8)],1)*1e3
    print(tag,f'{time.time()-w:.0f} s wall | beats {"".join(LET[q] for q in lab)} at {np.round(r,4)}, FIRE {tr.round(4)}, go after FIRE {[round((q-max(tr[tr<q-.07],default=np.nan))*1e3,2) for q in g_]} ms | nW {np.round(pw,2)} sum {sum(pw):.2f}\n features mV',X.round(1).tolist(),flush=True)
if __name__=='__main__':
    if A[0]=='prep': prep(A[1])
    else: go(A[1],A[2],float(A[3]),float(A[4]))
