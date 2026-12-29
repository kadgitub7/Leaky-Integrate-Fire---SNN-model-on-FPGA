"""Hand calculations against fitted or simulated values, and confusion tables of single records. Run in feature_extractor/. Prints and writes data/theory_checks.txt"""
import numpy as np,sys; out=[]; pr=lambda *a:(print(*a),out.append(' '.join(map(str,a))))
o=np.load('results/otadc.npy'); o2=np.load('results/otadc2.npy'); cm=lambda w,l=None:2e-15*w*(l or w)+.38e-15*(w+(l or w))
for n,q in (('fe9',o),('fe2',o2)):
    s=np.gradient(q[:,1],q[:,0]); i=np.argmin(abs(q[:,1]-.393)); j=(q[:,1]>.25)&(q[:,1]<.6); pr(n,'OTA dc gain at 0.393 V',round(s[i],1),'range over 0.25-0.6 V',round(s[j].min(),1),round(s[j].max(),1))
    A=s[i]; ci,cf,cp,f=((cm(130),cm(6),4.85e-12,1.039) if n=='fe9' else (cm(120),cm(7),3.01e-12,1.434)); cf*=f; ideal=ci/cf; pr('  Cin %.2f pF Cf %.1f fF, ideal ratio %.0f, closed loop %.1f'%(ci*1e12,cf*1e15,ideal,ideal/(1+(ideal+1+cp/cf)/A)))
    if n=='fe9': cf2=cf+44e-15; r=ci/cf2; pr('  with 44 fF of wiring across Cf: %.1f'%(r/(1+(r+1+cp/cf2)/A)))
I=32e-12; vb=.297
for c,t in ((1.436,14.34),(4.785,60.1-14.34),(6.317,120.1-60.1)): pr(f'delay cell {c} pF: C vb / I = {c*1e-12*vb/I*1e3:.1f} ms, model fitted to transistors {t:.1f} ms')
pr('ring period: %.1f ms from 2.32 pF'%((2.22+.1)*1e-12*vb/I*1e3),'fitted 23.7'); pr('RR ramp: %.3f V/s from I/3 on 61.5 pF, fitted 0.178'%(I/3/61.5e-12)); pr('high-pass: slew 0.652 V/s x 6 pF = %.2f pA; mirror 3 x L65 in series %.2f pA; corner %.2f Hz'%(.652*6.04,32*20/195,.652/2/np.pi/.0742)); pr('kT/C noise 1 pF at 37 C %.0f uV, 2 pF %.0f'%((1.38e-23*310/1e-12)**.5*1e6,(1.38e-23*310/2e-12)**.5*1e6)); pr('average weight',2/32)
r=np.load('results/report_DS2.npz'); P,Y,Q=r['P'],r['Y'],r['Q']; pr('P',np.unique(P),'Q sample',np.unique(Q)[:30])
for k in (232,213,233,222,210,200):
    m=Q.astype(int)==k; C=np.zeros((5,6),int); np.add.at(C,(Y[m].astype(int),np.where(P[m]==9,5,P[m]).astype(int)),1); pr('record',k,'rows N S V F, columns N S V F Q none',C[:4].tolist())
m=(Q.astype(int)!=232)&(Y==1); pr('S recall without 232: %d of %d = %.1f %%'%((P[m]==1).sum(),m.sum(),100*(P[m]==1).mean())); m=(Q.astype(int)!=213)&(Y==3); pr('F recall without 213: %d of %d'%((P[m]==3).sum(),m.sum()))
m=np.isin(Q.astype(int),[232]); pr('N-only answer accuracy %.2f'%(100*(Y==0).mean()))
a=np.load('results/all_DS2.npz'); V=a['V']; rr=a['rr']; 
for k in (232,): 
    m=a['rec'].astype(int)==k; pr('232 median RR by class',{c:round(float(np.median(rr[m&(a['y']==i)])),3) for i,c in enumerate('NS')},'share of S beats whose previous beat was also S',round(float(np.mean((a['y'][m]==1)[1:]&(a['y'][m]==1)[:-1])/np.mean((a['y'][m]==1)[1:])),3))
open('../../../engineering_reference/data/theory_checks.txt','w',encoding='utf-8').write('\n'.join(out))
