"""Waveform figure for the design document, from the transistor-level pickles."""
import pickle; from ckt import *; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
S=[(113,4.3,6.9,'Record 113: tall T-waves'),(208,8.2,10.8,'Record 208: PVCs among normal beats'),(205,2.4,5.0,'Record 205: ventricular run, one missed small beat')]
fig,A=plt.subplots(2,3,figsize=(15,6.2),sharex='col',gridspec_kw=dict(height_ratios=[1,1.25]))
for j,(r,a,b,tt) in enumerate(S):
    o=pickle.load(open(os.path.join(CACHE,'tt37_%d.pkl'%r),'rb')); t=o['t']; m=(t>=a)&(t<=b); e0=np.median(o['e0']); k=(o['ecg_t']>=a)&(o['ecg_t']<=b)
    X=A[0,j]; X.plot(o['ecg_t'][k]-a,o['ecg'][k],color='#333333',lw=1.2); f=[x for x in o['fires'] if a<=x<=b]; X.plot(np.array(f)-a,np.interp(f,o['ecg_t'],o['ecg']),'v',color='#c2410c',ms=8,label='FIRE'); X.set_title(tt,fontsize=11,loc='left')
    Y=A[1,j]; Y.fill_between(t[m]-a,0,1,where=o['refr'][m]>.45,color='#e5e7eb',transform=Y.get_xaxis_transform(),label='refractory',lw=0)
    for q,c,l in (('e','#333333','rectified ECG (e)'),('ph','#94a3b8','peak hold (ph)'),('vth','#1d4ed8','threshold (vth)')): Y.plot(t[m]-a,(o[q][m]-e0)*1e3,color=c,lw=1.4,label=l)
    Y.set_xlabel('time (s)')
    for q in (X,Y): q.spines[['top','right']].set_visible(False)
A[0,0].set_ylabel('ECG at detector (mV)');A[1,0].set_ylabel('above zero-signal level (mV)');h0,l0=A[0,0].get_legend_handles_labels();h1,l1=A[1,0].get_legend_handles_labels();plt.tight_layout(rect=(0,.06,1,1));fig.legend(h0+h1,l0+l1,loc='lower center',ncol=5,frameon=False,fontsize=10);plt.savefig('results/waveforms.png',dpi=110)
