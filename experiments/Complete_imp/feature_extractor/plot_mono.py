"""figure of the four complete-system single runs (mono.py): lead 1 after the amplifier with trigger and answer, and the five class lines around the answer -> results/mono_final.png"""
import numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
BL,INK,MUT,GR,SF='#257de0','#191919','#666666','#b5b5b5','#ffffff'; LET='NSVFQ'
plt.rcParams.update({'font.family':'Segoe UI','font.size':10,'text.color':INK,'axes.labelcolor':MUT,'xtick.color':MUT,'ytick.color':MUT,'axes.edgecolor':GR,'axes.facecolor':SF,'figure.facecolor':SF})
f,ax=plt.subplots(2,4,figsize=(13,6.2),sharey='row',gridspec_kw=dict(height_ratios=[1.5,1],hspace=.42,wspace=.1))
for j,(tag,L) in enumerate((('221_624','N'),('232_145','S'),('228_1424','V'),('213_1429','F'))):
    z=np.load(f'results/rec/mono_{tag}_tt_final.npz'); d=z['d']; t=d[:,0]*1e3; C={a:d[:,i+1] for i,a in enumerate(z['q'])}; up=lambda x:t[1:][(x[1:]>.45)&(x[:-1]<=.45)][0]; F=up(C['v(x1.trig)']); G=up(C['v(x1.go)']); Y=[C[f'v(y{i})'] for i in range(5)]; w=[i for i in range(5) if Y[i][-1]>.9][0]
    a=ax[0,j]; a.plot(t-F,(C['v(x1.ecg1)']-C['v(x1.vcm)'][0])*1e3,color=BL,lw=2); a.set_xlim(-28,t[-1]-F); a.axvline(0,color=MUT,lw=1); a.axvline(G-F,color=MUT,lw=1,ls=(0,(4,3))); a.set_title(f'{tag[:3]}: annotated {L}, answer {LET[w]}',loc='left',fontsize=11,fontweight='bold'); a.set_xlabel('ms after the trigger')
    a.text(3,.985,'trigger',transform=a.get_xaxis_transform(),va='top',color=MUT,fontsize=9); a.text(G-F-3,.985,'answer',transform=a.get_xaxis_transform(),va='top',ha='right',color=MUT,fontsize=9)
    b=ax[1,j]; k=(t>G-.0005)&(t<G+.005); s=(t[k]-G)*1e3
    for i in range(5):
        y=Y[i][k]/1.8*.72+(4-i); b.plot(s,y,color=BL if i==w else GR,lw=2,solid_capstyle='butt')
    b.set_yticks([4.1,3.1,2.1,1.1,.1],list(LET)); b.set_ylim(-.25,5); b.set_xlim(-.5,5); b.set_xlabel('us after the feature capture ends'.replace('us','\u00b5s'))
    for q in (a,b): q.spines[['top','right']].set_visible(False); q.tick_params(length=0)
    a.grid(axis='y',color='#e6e6e6',lw=.8); a.set_axisbelow(True)
ax[0,0].set_ylabel('lead 1 after the amplifier, mV'); ax[1,0].set_ylabel('class lines, 0 to 1.8 V')
f.text(.125,.965,'Complete transistor-level system, one simulation per beat: 1.8 V and two ECG leads in, class out',fontsize=13,fontweight='bold')
f.savefig('results/mono_final.png',dpi=140,bbox_inches='tight'); print('ok')
