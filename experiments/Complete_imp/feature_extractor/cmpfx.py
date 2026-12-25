"""transistor feature extractor against the twin on the same window: fits the few hardware constants (delays, slopes, capacitor ratios) and prints what is left. usage: cmpfx.py run:t0 ..."""
from sc import *; SAVE='trig go vcm vb e0 e1 busy bd ps pr rm rr em f0 f1 f2 f3 f4 f5 f6 f7 vh h0 h1 m0 m1 q14 q69 q83 upd trk ck s0 s1 la lb rst i'.split(); NM='F1 F4 F2 F5 F6 F3 F7 F8'.split()
RUN=os.path.join(os.environ['TEMP'],'clf2')
def load(tag): z=np.load(f'{RUN}/{tag}.npz'); return z['d'][:,0],{q:z['d'][:,i+1] for i,q in enumerate(SAVE)},z['r']
if __name__=='__main__':
    S,W=[],[]
    for a in sys.argv[1:]:
        tag,t0=a.split(':'); k=tag.split('_')[1]; t0=float(t0); t,C,r=load(tag); E=lambda n:t[1:][(C[n][1:]>.45)&(C[n][:-1]<=.45)&(t[1:]>.05)]; go,bd,q14,q69,q83,ck=(E(n) for n in ('go','bd','q14','q69','q83','ck')); at=lambda n,x:np.interp(x,t,C[n])
        print(k,'triggers',len(r),'go',len(go),'delays ms',[f'{(np.array(x[:len(r)])-r[:len(x)]).mean()*1e3:.2f}' for x in (bd,q14,q69,q83)],'clock ms',np.round(np.diff(ck)[np.diff(ck)<.035].mean()*1e3,2),'supply nA',(-np.trapezoid(C['i'],t)/t[-1]*1e9).round(2))
        o=np.load(f'{R_}/rec/amp_{k}.npz')['o'][int(t0*FU):int((t0+t[-1])*FU)].astype(float)*.985; u=np.arange(len(o))/FU
        for l in (0,1):   # high-pass corner and follower gain from the waveform
            y=np.interp(u,t,C[f'e{l}']-C['vcm']); b=min(((np.std((y-G*hp2(o[:,l],1/FU,UT2*2*np.pi*f,UT2))[150:]),f,G) for f in np.arange(.6,2.6,.1) for G in (.92,.94,.96,.98,1.))); h=b[2]*hp2(o[:,l],1/FU,UT2*2*np.pi*b[1],UT2); print(f'   lead {l}: corner {b[1]:.1f} Hz gain {b[2]:.2f} misfit rms {b[0]*1e3:.2f} mV mean {np.mean((y-h)[150:])*1e3:.1f}, swing {np.ptp(y)*1e3:.0f} mV')
        if len(go)!=len(r): print('   MISMATCH in number of beats'); continue
        X=np.array([[at(f'f{i}',g_+2e-6)-at('vcm',g_) for i in range(8)] for g_ in go])*1e3; e=lambda x:at('e0',x)-at('vcm',x)
        # what each feature should be from the simulated waveforms themselves (tests the switched capacitors only)
        Y=np.zeros_like(X); Y[:,7]=(at('e0',bd)-at('vcm',bd))*1e3; Y[:,4]=(at('e0',q83)-at('vcm',q83))*1e3; Y[:,6]=(at('e0',q69)-at('e0',q14))*1e3
        for i in range(len(r)):
            c_=ck[ck<r[i]]; Y[i,3]=np.nan if len(c_)<9 else (at('e0',c_[-6])-(.67*at('e0',c_[-9])+.33*at('e0',c_[-10] if len(c_)>9 else c_[0])))*1e3
        Y[:,5]=(at('e0',bd)-at('m0',r-1e-3))*1e3; Y[:,1]=(at('e1',bd)-at('m1',r-1e-3))*1e3; ps=E('pr'); Y[:,2]=(at('rr',ps[:len(r)])-at('rr',r-1e-3))*1e3; Y[:,0]=(at('rr',ps[:len(r)])-at('em',r-1e-3))*1e3
        S.append(X); W.append(Y)
        for i in range(len(r)): print('   beat',i,'sim',X[i].round(1),'| target',Y[i].round(1))
    X,Y=np.concatenate(S),np.concatenate(W)
    for j,n in enumerate(NM):
        v=np.isfinite(Y[:,j]); P=np.polyfit(Y[v,j],X[v,j],1); print(f'{n}: ratio {P[0]:.3f} offset {P[1]:.1f} mV, left over rms {np.std(X[v,j]-np.polyval(P,Y[v,j])):.2f} mV of {np.ptp(Y[v,j]):.0f} mV')
