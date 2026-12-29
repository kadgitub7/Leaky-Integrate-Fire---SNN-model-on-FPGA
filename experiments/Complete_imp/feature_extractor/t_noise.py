"""thermal and flicker noise of the classifier blocks (typical corner, 37 C, 1 Hz to 1 GHz), each with its real load; all blocks sit in one netlist, one noise analysis per output.
usage: t_noise.py sim -> results/noise_blocks.npz | WTS=weights_v2 t_noise.py mc -> decisions that flip on DS1 beats"""
import sys; ARGS=sys.argv[1:]; sys.argv=['x']
if ARGS[0]=='sim':
    from fx import *; import sp,chip; from clsys import channel,bufdef,vcmdef,iface,DC,WPI
    S=chip.subckts(); a,_=bufdef(8); assert a in S; S=S.replace(a,'\n'.join(bufdef(w)[1] for w in sorted(set(WPI)))); a,b=vcmdef(50); assert a in S; S=S.replace(a,b); c,h=iface(); c=np.asarray(c)+DC; F='F1 F4 F2 F5 F6 F3 F7 F8'.split()
    L=[f'* noise\n{sp.lib("tt")}\n{sp.OPT.replace(" klu"," sparse")}\n.temp 37\n{S}\nVdd vdd 0 1.8\nVda vdda 0 1.8\nVen enb 0 0\nXbias pb nb vdd biasgen\nVcm vcm 0 .2907\nVrp8 rp8 0 .4347']; O=[]
    for G in (50,100,175): L+=[f'Vn{G} rw{G} vcm dc {-.2/(40e3*G*1e-6):.5f} ac 1\nRcn{G} rw{G} cn{G} {1e6/G:.1f} noisy=0\nCcn{G} cn{G} 0 100f\nXun{G} cn{G} vcm hn{G} pb vdd neuron\nChn{G} hn{G} 0 100f\nRln{G} hn{G} vcm 21k noisy=0']; O.append((f'neuron, column {G} uS',f'v(hn{G})',f'Vn{G}'))
    for i in range(8): L+=[f'Vf{i} f{i} vcm dc {.15+c[i] if i==1 else c[i]+.6*h[i]:.5f} ac 1']+channel(i,c[i],h[i],0)+[f'Rar{i} rn{i} vcm 2.6k noisy=0\nRbr{i} rp{i} vcm 2.6k noisy=0\nCar{i} rn{i} 0 60f\nCbr{i} rp{i} 0 60f']; O.append((f'input channel {F[i]}, (rp-rn)/2',f'v(rp{i},rn{i})',f'Vf{i}'))
    L+=['Vh hx vcm dc .12 ac 1\nRg hx e 1.6k noisy=0\nCe e 0 300f\nXs e vcm iq pb vdd sink\nRi vdd iq 1k noisy=0','Vr vref 0 dc .2907 ac 1\nXv vref vb2 pb vdd vcmbuf\nCv vb2 0 4p\nCg vb2 0 8p']; O+=[('class current copy, into 1 kohm','v(iq)','Vh'),('reference buffer','v(vb2)','Vr')]; o=os.environ['TEMP'].replace('\\','/')+'/clf2/nzall'
    C=['.control','set num_threads=1','op','print '+' '.join(re.sub(r'v\((\w+),(\w+)\)',r'v(\1) v(\2)',q[1]) for q in O)]
    for k,(_,v,s) in enumerate(O): C+=[f'noise {v} {s} dec 8 1 1g',f'setplot noise{2*k+1}',f'wrdata {o}{k}.txt onoise_spectrum']
    r=sp.run('nzall','\n'.join(L+C+['quit','.endc','.end',''])+'\n',data=False,timeout=900); print('\n'.join(x for x in r.split('\n') if re.match(r'v\(|vdd|Error|error',x.strip()))[:2500]); R=[]
    for k,(nm,_,_) in enumerate(O):
        d=np.loadtxt(f'{o}{k}.txt'); f,s=d[:,0],d[:,1]/(2 if 'channel' in nm else 1); T=lambda lo,hi:np.sqrt(np.trapezoid(np.where((f>=lo)&(f<=hi),s**2,0),f)); R.append((T(1,1e9),T(1,1e4))); print(f'{nm}: {R[-1][0]*1e3:.3f} mV rms, of this below 10 kHz {R[-1][1]*1e3:.3f} mV, density at 100 kHz {np.interp(1e5,f,s)*1e9:.0f} nV/rtHz',flush=True)
    np.savez('results/noise_blocks.npz',names=np.array([q[0] for q in O]),val=np.array(R))
if ARGS[0]=='mc':      # fresh noise for every beat on both rows of every channel (each sqrt(2) times the measured difference noise), all 64 neurons, the common reference and the class currents; thermal noise of the ReRAM cells added
    from train2 import *
    z=np.load('results/noise_blocks.npz'); v=z['val'][:,0]; n=as2(load()[0]); d=np.load(f'{R_}/ds1_inputs.npz'); x=torch.tensor(d['x']); y=d['y']; gp,gn,g2=[q.detach() for q in n.conduct()]; G=(gp+gn).sum(0); f=1+N_.RF*G; BW=5e6; q=torch.Generator().manual_seed(7)
    hn=torch.tensor(np.interp(G.numpy()*1e6,(50,100,175),v[:3]).astype('f4')); hn=torch.sqrt(hn**2+4*1.38e-23*310*G*BW*N_.RF**2); row=torch.tensor(np.r_[v[3:11],v[3:11].max()].astype('f4'))*2**.5; print('weights',os.environ.get('WTS','weights'),'| neuron output noise %.2f to %.2f mV'%(hn.min()*1e3,hn.max()*1e3)); r=lambda *s:torch.randn(s,generator=q)
    def go(k):
        o=[]
        for b in x.split(4000):
            m=len(b); vo=(r(m,64)*hn/f+r(m,1)*float(v[12]))*k; I=n.currents(b,(gp,gn,g2),(vo,[r(m,9)*row*k,r(m,9)*row*k],1.,None)).detach()*1e6; o.append(I+r(m,5)*float(v[11])*1e3*k)
        return torch.cat(o).numpy()
    I0=go(0.); p0=I0.argmax(1); s=np.sort(I0,1); mg=s[:,-1]-s[:,-2]
    for k,t in ((1.,'as simulated'),(2.,'twice'),(4.,'four times')):
        P=[go(k) for _ in range(3)]; e=np.concatenate([(a-a.mean(1,keepdims=True))-(I0-I0.mean(1,keepdims=True)) for a in P]); fl=np.mean([a.argmax(1)!=p0 for a in P],0); print(f'noise {t}: class currents {e.std():.2f} uA rms without common part | decisions flipped {fl.mean()*100:.3f} % (margin below 2 uA: {fl[mg<2].mean()*100:.1f} % of {int((mg<2).sum())}, above 5 uA: {fl[mg>5].mean()*100:.4f} %) | accuracy {100*(p0==y).mean():.2f} -> '+' '.join(f'{100*(a.argmax(1)==y).mean():.2f}' for a in P),flush=True)
