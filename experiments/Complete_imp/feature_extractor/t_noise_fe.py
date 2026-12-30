"""noise of the extractor (issue O11), typical corner, 37 C: high-pass with follower, common level, unit current mirrors and trip transistor of the delay cells (ngspice noise analysis at the working point), sampling noise kT/C and shot-noise accumulation of the timers (calculated). Then fresh noise of this size on the 8 features of all DS1 beats.
usage: WTS=weights_v2 t_noise_fe.py sim | mc  -> results/noise_fe.txt"""
import sys; ARGS=sys.argv[1:]; sys.argv=['x']; k,q=1.380649e-23,1.602e-19; T=310.
F='F1 F4 F2 F5 F6 F3 F7 F8'.split()
if ARGS[0]=='sim':
    from fx import *; import sp; s=open('spice/ecg_system_v10.spice').read(); fx=re.search(r'(?ms)^\.subckt fxcore .*?^\.ends',s)[0].split('\n'); pick=lambda *n:[l for l in fx if l.split(' ')[0] in n]
    H=f'* n\n{sp.lib("tt")}\n.option gmin=1e-16 abstol=1e-15 reltol=1e-5\n.temp 37\nVdd vdd 0 .879'; Q=dict(vb=.297,pv=.248,vh=.4302)
    A=[H,'Vb vb 0 .297 ac 1','Vpv pv 0 .248']+['Xs x pv vdd vdd sky130_fd_pr__pfet_01v8 w=0.42u l=40u mult=2','Vx x_ 0 .35','Rx x x_ 1e8 noisy=0','Xt1 rm pv vdd vdd sky130_fd_pr__pfet_01v8 w=0.42u l=60u','Vrm rm_ 0 .15','Rr rm rm_ 1e8 noisy=0','Xk xk vb 0 0 sky130_fd_pr__nfet_01v8 w=0.42u l=20u','Vk xk_ 0 .4','Rk xk xk_ 1e8 noisy=0']
    B=[H]+[f'V{a} {a} 0 {b}' for a,b in Q.items() if a!='pv']+['Ve ecg0 0 dc .3 ac 1']+pick('Xbr','Xbs','Xbc','Xh0','Xha0','Xhb0','Xhc0','Xhd0','Xhe0','Xhf0','Xhg0','Xf0','Xg0')+['Cl e0 0 26p','.nodeset v(h0)=.43 v(vcm)=.292 v(e0)=.292 v(hx0)=.35 v(ht0)=.15']
    o=os.environ['TEMP'].replace('\\','/')+'/clf2/nzfe'; O=[(B,'high-pass and follower, signal','v(e0)','Ve',.05,1e5),(B,'common level','v(vcm)','Ve',.05,1e5),(A,'delay cell current, x1e8','v(x)','Vb',.05,1e4),(A,'RR timer current, x1e8','v(rm)','Vb',.05,1e4),(A,'trip transistor and its unit current, x1e8','v(xk)','Vb',.05,1e4)]; val={}; m={}
    for tg,N_,sh in (('b',B,'v(e0) v(vcm) v(h0) v(hx0)'),('a',A,'i(vx) i(vrm) i(vk)')):
        C=['.control','set num_threads=1','op','print '+sh]; c=0
        for i,(n_,_,v,z,a,b) in enumerate(O):
            if n_ is N_: c+=1; C+=[f'noise {v} {z} dec 10 {a} {b}',f'setplot noise{2*c-1}',f'wrdata {o}{i}.txt onoise_spectrum']
        N_=[re.sub(r'^X(\S+) (\S+) (\S+) sky130_fd_pr__cap_mim_m3_1 w=(\S+) l=(\S+)',lambda q:f'Cm{q[1]} {q[2]} {q[3]} {2*float(q[4])*float(q[5])+.38*(float(q[4])+float(q[5])):.1f}f',l) for l in N_]      # plain capacitors: with the MIM model the working-point solver stops at a wrong solution
        r=sp.run('nzfe'+tg,'\n'.join(N_+C+['quit','.endc','.end',''])+'\n',data=False,timeout=200); print('\n'.join(x for x in r.split('\n') if ' = ' in x and 'TEMP' not in x or 'rror' in x)[:1500]); m.update({x.split('=')[0].strip():float(x.split('=')[1].split()[0]) for x in r.split('\n') if ' = ' in x and 'TEMP' not in x})
    for i,(_,nm,*_) in enumerate(O): d=np.loadtxt(f'{o}{i}.txt'); f,y=d[:,0],d[:,1]; val[i]=(f,y); print(f'{nm}: {np.sqrt(np.trapezoid(y**2,f))*1e6:.1f} uV rms, 1 Hz {np.interp(1,f,y)*1e6:.2f} uV/rtHz, 100 Hz {np.interp(100,f,y)*1e6:.3f}')
    np.savez('results/noise_fe.npz',**{f'f{i}':v[0] for i,v in val.items()},**{f'y{i}':v[1] for i,v in val.items()})
    ix,ir=abs(m['i(vx)']),abs(m['i(vrm)'])
    def ramp(i,I,t):      # relative error of a capacitor charge collected for t seconds with the simulated current noise: sinc-weighted integral
        f,y=val[i]; y=y*1e-8; fr=np.geomspace(.05,1e4,4000); S=np.interp(fr,f,y**2); w=(np.sin(np.pi*fr*t)/(np.pi*fr*t))**2; return np.sqrt(np.trapezoid(S*w,fr))/I
    ik=abs(m['i(vk)']); f,y=val[4]; gm=ik/(1.35*k*T/q); vk=np.sqrt(np.trapezoid(np.where(f<3e3,(y*1e-8/gm)**2,0),f))      # trip level: noise of the comparing transistor and its unit load (twice the power), referred to its gate, up to 3 kHz
    for nm,C_,t in (('d1 14 ms',.718e-12,.0137),('d2 46 ms',2.39e-12,.046),('d3 61 ms',3.16e-12,.0607)): a=ramp(2,ix,t); b=vk*2**.5/(ix*t/C_); print(f'delay {nm}: charging noise {a*100:.3f} %, trip level {vk*2**.5*1e3:.3f} mV of {ix*t/C_*1e3:.0f} mV = {b*100:.3f} % -> jitter {t*1e3*np.hypot(a,b):.3f} ms')
    a=ramp(3,ir,.8); print(f'RR timer 0.8 s: {a*100:.3f} % = {a*145:.3f} mV of 145 mV')
if ARGS[0]=='mc':      # the features carry: two follower samples (20 uV each), up to three kT/C samples of 1 to 6 pF (65 to 27 uV), timer jitter below 0.04 ms (times the ECG slope). Together below 0.15 mV; drawn at this size and larger on all DS1 beats. The noise of the amplifiers (11 uV at the electrodes, 1.2 mV at their outputs) is already in every score
    from train2 import *; from clsys import iface; c,h=iface(); n=as2(load()[0]); d=np.load(f'{R_}/ds1_inputs.npz'); x=torch.tensor(d['x']); y=d['y']; g_=torch.Generator().manual_seed(5); H_=torch.tensor(np.asarray(h).astype('f4'))
    G=tuple(w.detach() for w in n.conduct()); f=lambda x:torch.cat([n.currents(b,G) for b in x.split(6000)]).detach().numpy().argmax(1); p0=f(x); print('half ranges mV',np.round(np.asarray(h)*1e3,1))
    for mv in (.15,.5,1.,2.): P=[f((x+torch.randn(x.shape,generator=g_)*mv*1e-3*.15/H_).clamp(-.15,.15) if False else x+torch.randn(x.shape,generator=g_)*mv*1e-3*.15/H_) for _ in range(3)]; print(f'{mv} mV rms on every feature: decisions flipped {100*np.mean([(p!=p0).mean() for p in P]):.3f} % | accuracy {100*(p0==y).mean():.2f} -> '+' '.join(f'{100*(p==y).mean():.2f}' for p in P))
