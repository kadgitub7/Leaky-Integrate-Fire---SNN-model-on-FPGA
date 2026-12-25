"""one real beat pair (record 208, 2 beats) through the transistor-level chain. usage: plot_e2e.py run"""
from sc import *; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
tag=sys.argv[1]; src=open('e2e.py').read(); i=src.index('SV=['); S=eval(src[i+3:src.index('\n',i)]); z=np.load(f'{R_}/{tag}.npz'); k=str(z['rec']); t0=float(z['t0']); d=np.loadtxt(f"{os.environ['TEMP']}/clf2/{tag}.txt",skiprows=1); t=d[:,0]*1e3; C={q:d[:,1+j] for j,q in enumerate(S)}
n=int(d[-1,0]*FU); x=record(k)[0][int(t0*FU):int(t0*FU)+n]; u=np.arange(n)/FU*1e3; A,B='#2a78d6','#c2571a'; G='#52514e'
F,ax=plt.subplots(4,1,figsize=(10,9.5),sharex=True,height_ratios=[1,1.1,1.1,.8])
def ends(a,xy): [a.text(1.01,.68-.25*j,s,transform=a.transAxes,color=c,va='center',fontsize=10) for j,(s,y,c) in enumerate(xy)]
ax[0].plot(u,x[:,0],color=A,lw=1.6); ax[0].plot(u,x[:,1],color=B,lw=1.6); ax[0].set_ylabel('electrodes, mV'); ends(ax[0],[('lead 1',x[-1,0]+.35,A),('lead 2',x[-1,1]-.35,B)])
v=C['v(vcm)']; e0,e1=(C['v(xf.e0)']-v)*1e3,(C['v(xf.e1)']-v)*1e3; ax[1].plot(t,e0,color=A,lw=1.6); ax[1].plot(t,e1,color=B,lw=1.6); ax[1].set_ylabel('amplified and\nhigh-passed, mV'); ends(ax[1],[('lead 1',e0[-1]+35,A),('lead 2',e1[-1]-35,B)])
f5,f2=(C['v(f5)']-v)*1e3,(C['v(f2)']-v)*1e3; ax[2].plot(t,f5,color=A,lw=1.6); ax[2].plot(t,f2,color=B,lw=1.6); ax[2].set_ylabel('two of the eight\nfeature pins, mV'); ends(ax[2],[('F3',25,A),('F2',-25,B)])
ax[3].plot(t,C['v(trig)']/.9*.8+2.4,color=G,lw=1.4); ax[3].plot(t,C['v(xf.busy)']/.9*.8+1.2,color=G,lw=1.4); ax[3].plot(t,C['v(go)']/.9*.8,color=G,lw=1.4); ax[3].set_yticks([.4,1.6,2.8],['go: classify','busy','R-peak trigger']); ax[3].set_xlabel('time, ms')
for a in ax: a.set_xlim(20,970); a.spines[['top','right']].set_visible(False); a.grid(axis='y',color='#e6e5e1',lw=.7); [a.axvline(q*1e3,color='#b9b8b2',lw=.8,ls=':') for q in z['r']]
L='NSVFQ'; ax[0].set_title(f'Record {k}, t = {t0:.1f} s: electrode voltages to feature pins, all SKY130 transistors (ngspice, 37 C)',loc='left',fontsize=11)
ax[2].set_ylim(-60,25); plt.tight_layout(); plt.savefig('results/e2e_waveforms.png',dpi=110)
