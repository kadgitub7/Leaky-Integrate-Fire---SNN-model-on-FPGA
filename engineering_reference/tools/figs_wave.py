"""Waveforms of the complete-netlist runs (results/rec/mono_*_tt_v12.npz). python figs_wave.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from figs_data import *
def load(n): z=np.load(os.path.join(R,'rec',f'mono_{n}_tt_v12.npz')); d=z['d']; k={str(q)[2:-1].replace('x1.','') :i+1 for i,q in enumerate(z['q'])}; return d[:,0]*1e3,{a:d[:,i] for a,i in k.items()}
def edge(t,v,h=.45): i=np.where((v[1:]>h)&(v[:-1]<=h))[0]; return t[i+1]
RUN=dict(N='221_624',S='232_145',V='228_1424',F='213_1429')
def panel(a,name): a.text(-.005,.5,name,transform=a.transAxes,ha='right',va='center',fontsize=8); a.set_yticks([]); a.tick_params(length=0,labelsize=7.5); a.spines['left'].set_visible(False); a.spines['bottom'].set_color('#ddd')
def rpeak():
    t,v=load(RUN['V']); f0=edge(t,v['trig'])[0]; x=t-f0; m=(x>-50)&(x<60); f,A=plt.subplots(5,1,figsize=(6.6,4.9),sharex=True,gridspec_kw=dict(height_ratios=[1.7,1.6,.5,.5,.5],hspace=.16)); a=A[0]; a.plot(x[m],v['ecg1'][m]*1e3,color=S1,lw=1.8); panel(a,'amplifier\noutput ecg'); a.text(2,v['ecg1'][m].max()*1e3-8,f"{v['ecg1'][m].max()*1e3:.0f} mV",fontsize=7.5,color=MUT)
    a=A[1]; a.plot(x[m],v['d_e'][m]*1e3,color=S1,lw=1.8,label='energy e'); a.plot(x[m],v['d_vth'][m]*1e3,color=S2,lw=1.6,label='threshold vth'); a.plot(x[m],v['d_ph'][m]*1e3,color=S3,lw=1.4,label='held peak ph'); panel(a,'detection\nsignals'); a.legend(frameon=False,fontsize=7.5,loc='lower right',bbox_to_anchor=(1.0,.0),ncol=1)
    for a,k,n in zip(A[2:],('d_arm','trig','d_win'),('ARM','FIRE','WIN')): a.fill_between(x[m],0,v[k][m],color='#9dc8f7',lw=0); a.plot(x[m],v[k][m],color=S1,lw=1.2); a.set_ylim(-.08,1.0); panel(a,n)
    for a in A: a.axvline(0,color='#999',lw=.8,ls=':')
    A[-1].set_xlabel('time after FIRE, ms   (record 228, ventricular beat, complete netlist)'); save(f,'wave_detector')
def timing():
    t,v=load(RUN['V']); f0=edge(t,v['trig'])[0]; g=edge(t,v['go'])[0]; x=t-f0; m=(x>-50)&(x<137); P=[('ecg1','lead 1',1),('ecg2','lead 2',1),('trig','FIRE',0),('xfx.busy','busy',0),('xfx.ck','ring clock',0),('xfx.e0','follower e0',1),('f7','F8 (R)',1),('f6','F7 (R+14 → R+60)',1),('f4','F6 (R+120)',1),('f3','F5 (P wave)',1),('go','go',0),('y2','class V',0)]; f,A=plt.subplots(len(P),1,figsize=(6.8,7),sharex=True,gridspec_kw=dict(height_ratios=[1.3 if q[2] else .55 for q in P],hspace=.12))
    for a,(k,n,an) in zip(A,P):
        y=v[k][m]
        if an: a.plot(x[m],y*1e3,color=S1,lw=1.6); lo,hi=np.interp([.012,.988] if k=='f3' else [0,1],np.linspace(0,1,len(y)),np.sort(y))*1e3; a.set_ylim(lo-.12*(hi-lo),hi+.12*(hi-lo)); a.text(1.005,.5,f'{lo:.0f} to\n{hi:.0f} mV',transform=a.transAxes,fontsize=6.8,color=MUT,va='center')
        else: a.fill_between(x[m],0,y,color='#9dc8f7',lw=0); a.plot(x[m],y,color=S1,lw=1.1); a.set_ylim(-.05*y.max(),1.12*y.max())
        panel(a,n)
        for q in (0,14.3,60.1,g-f0): a.axvline(q,color=S2,lw=.8,ls=':')
    for q,s in ((0,'FIRE'),(14.3,'+14'),(60.1,'+60'),(g-f0,f'+{g-f0:.0f} ms')): A[0].text(q,1.05,s,transform=A[0].get_xaxis_transform(),ha='center',fontsize=7.5,color=MUT)
    A[-1].set_xlabel('time after FIRE, ms   (record 228, ventricular beat, complete netlist)'); save(f,'wave_timing')
def answer():
    t,v=load(RUN['V']); g=edge(t,v['go'])[0]; x=(t-g)*1e3; m=(x>-.5)&(x<4); f,A=plt.subplots(5,1,figsize=(6.6,4.4),sharex=True,gridspec_kw=dict(height_ratios=[.6,.6,.9,1.3,.8],hspace=.18))
    for a,k,n in zip(A,('go','en'),('go','enable en')): a.plot(x[m],v[k][m],color=S1,lw=1.5); a.set_ylim(-.1,2); panel(a,n)
    a=A[2]; a.plot(x[m],v['xcls.vdd'][m],color=S1,lw=1.5); panel(a,'switched\nsupply vdd'); a.set_ylim(-.1,2)
    a=A[3]
    for k,c,n in (('f7',S1,'F8'),('f5',S2,'F3'),('f6',S3,'F7')): a.plot(x[m],(v[k][m]-v['vcm'][m])*1e3,color=c,lw=1.5); a.text(4.05,(v[k][m][-1]-v['vcm'][m][-1])*1e3,n,fontsize=7.5,va='center')
    panel(a,'features\nfrom vcm'); a=A[4]
    for i,c in zip(range(5),'NSVFQ'): a.plot(x[m],v[f'y{i}'][m],color=S2 if c=='V' else G,lw=1.6 if c=='V' else 1.1)
    panel(a,'class lines'); a.set_ylim(-.1,2); y2=x[1:][(v['y2'][1:]>.9)&(v['y2'][:-1]<=.9)&(abs(x[1:])<5)][-1]; a.text(y2+.07,.75,f'V rises {y2:.2f} µs after go',fontsize=7.5,color=MUT); A[-1].set_xlabel('time after go, µs   (record 228, complete netlist)'); save(f,'wave_answer')
def four():
    f,A=plt.subplots(2,4,figsize=(6.9,3.3),gridspec_kw=dict(height_ratios=[1,1.1]))
    J=__import__('json').load(open(os.path.join(R,'mono_v12.json'))); fit={c:(J[f'mono_{RUN[c]}_tt_v12']['X'],J[f'mono_{RUN[c]}_tt_v12']['M']) for c in 'NSVF'}
    for j,c in enumerate('NSVF'):
        t,v=load(RUN[c]); f0=edge(t,v['trig'])[0]; x=t-f0; m=(x>-50)&(x<135); a=A[0,j]; a.plot(x[m],v['ecg1'][m]*1e3,color=S1,lw=1.3); a.axvline(0,color=S2,lw=.8,ls=':'); a.set_title(f"{RUN[c].split('_')[0]}: {c} → {J[f'mono_{RUN[c]}_tt_v12']['answer']}",loc='left',fontsize=9,fontweight='bold'); a.set_ylim(30,680); a.tick_params(length=0,labelsize=6.5); a.set_xlabel('ms after FIRE',fontsize=7); [a.spines[s].set_color('#ccc') for s in a.spines]
        a=A[1,j]; o=[CIRC.index(k) for k in FN]; s=np.array(fit[c][0])[o]; w=np.array(fit[c][1])[o]; a.barh(np.arange(8)-.19,s,.36,color=S1); a.barh(np.arange(8)+.19,w,.36,color=G); a.set_yticks(range(8),FN if j==0 else ['']*8,fontsize=7); a.set_ylim(7.6,-.6); a.set_xlim(-330,330); a.axvline(0,color='#999',lw=.7); a.tick_params(length=0,labelsize=6.5); a.set_xlabel('mV from vcm',fontsize=7); [a.spines[s].set_color('#ccc') for s in a.spines]
    A[0,0].set_ylabel('lead 1, mV',fontsize=7.5); f.legend([plt.Rectangle((0,0),1,1,color=S1),plt.Rectangle((0,0),1,1,color=G)],['complete netlist','circuit model'],ncol=2,frameon=False,loc='lower center',fontsize=7.5); f.tight_layout(rect=(0,.05,1,1)); save(f,'wave_four_beats')
def rrpart():
    t,v=load(RUN['S']); f0=edge(t,v['trig'])[0]; x=t-f0; m=(x>-30)&(x<15); f,A=plt.subplots(4,1,figsize=(6.4,3.6),sharex=True,gridspec_kw=dict(hspace=.18,height_ratios=[.5,1,1,1]))
    a=A[0]; a.plot(x[m],v['xfx.busy'][m],color=S1,lw=1.2); panel(a,'busy'); 
    for a,(ks,n) in zip(A[1:],(((('xfx.rm',S1,'ramp rm'),),'interval\nramp'),((('xfx.rr',S1,'rr'),('xfx.em',S2,'average em')),'held interval\nand average'),((('f2',S1,'F2'),('f0',S2,'F1')),'F1, F2'))):
        for k,c,l in ks: a.plot(x[m],v[k][m]*1e3,color=c,lw=1.6); a.text(15.2,v[k][m][-1]*1e3,f'{l}\n{v[k][m][-1]*1e3:.0f} mV',fontsize=7,va='center')
        panel(a,n)
    A[-1].set_xlabel('time after FIRE, ms   (record 232, early atrial beat, complete netlist)'); save(f,'wave_interval')
def startup():
    z=np.load(os.path.join(R,'startall_101_nt4.npz')); t=z['t'].astype(float); v={str(q)[2:-1].replace('x1.',''):z['d'][:,i+1] for i,q in enumerate(z['q'])}; s=np.linspace(0,3,12001); s[0]=1e-4; F=edge(t,v['trig'],.44); g=edge(t,v['go'],.44)
    f,A=plt.subplots(5,1,figsize=(6.8,5.4),sharex=True,gridspec_kw=dict(height_ratios=[1.1,1.1,1.5,.5,.5],hspace=.2)); y=np.interp(s,t,v['v09'])*1e3
    a=A[0]; a.plot(s,y,color=S1,lw=1.5); panel(a,'internal\nsupply'); a.set_ylim(820,895); a.text(3.02,y[-1],f'{y[-1]:.0f} mV',fontsize=7.5,va='center'); j=np.argmin(np.where(s>.5,y,1e9)); a.annotate(f'reset switches: {y[j]:.0f} mV',(s[j],y[j]),(s[j]+.12,832),fontsize=7.5,color=MUT,arrowprops=dict(arrowstyle='-',color='#999',lw=.7)); a.text(.06,832,'0.80 V after 4 ms (axis cut at 820 mV)',fontsize=7.5,color=MUT)
    a=A[1]
    for k,c,n,d in (('vb',S1,'bias vb',60),('vcm',S2,'vcm',-40)): w=np.interp(s,t,v[k])*1e3; a.plot(s,w,color=c,lw=1.5); a.text(3.02,w[-1]+d-10,f'{n} {w[-1]:.0f} mV',fontsize=7.5,va='center',color=c)
    panel(a,'bias and\ncommon mode'); a=A[2]; w=np.interp(s,t,v['ecg1'])*1e3; a.plot(s,w,color=S1,lw=1.2); panel(a,'amplifier\noutput ecg1'); a.text(3.02,w[-1],f'{w[-1]:.0f} mV',fontsize=7.5,va='center')
    a.text(1.1,w[(s>.95)&(s<1.4)].max()+45,'held in reset until 1.45 s',ha='center',fontsize=7.5,color=MUT)
    for i,r in enumerate(z['r']): a.axvline(r,color=S2,lw=.8,ls=':'); a.text(r,1.03,'R peak, '+('missed' if i==0 else f'{(F[np.argmin(abs(F-r))]-r)*1e3:.1f} ms'.replace('-','−')),transform=a.get_xaxis_transform(),ha='center',fontsize=7.5,color=MUT)
    for a,q,n in ((A[3],F,'FIRE'),(A[4],g,'go')):
        for x in q: ok=x>1.6; a.plot([x,x],[0,1],color=S1 if ok else G,lw=2)
        a.set_ylim(0,1.15); panel(a,n)
    A[4].set_xlabel('time after switching on the 1.8 V input, s   (record 101, typical corner; grey pulses: no beat)',fontsize=8); A[4].set_xlim(0,3); save(f,'wave_startup')
if __name__=='__main__':
    for g in ([globals()[k] for k in sys.argv[1:]] or (rpeak,timing,answer,four,rrpart,startup)): g()
