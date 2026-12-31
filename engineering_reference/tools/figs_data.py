"""Charts from result files (no simulation, no fitting).  python figs_data.py [name ...]"""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sch import *; import numpy as np
D=os.path.join(HERE,'..','data'); FX=os.path.join(HERE,'..','..','experiments','Complete_imp','feature_extractor'); R=os.path.join(FX,'results'); S1,S2,S3,S4,S5='#257de0','#f47230','#00b894','#f2a600','#6a4ce2'; G='#b9b9b9'
from matplotlib.colors import LinearSegmentedColormap; SEQ=LinearSegmentedColormap.from_list('b',['#ffffff','#cce3fd','#84b9f3','#257de0','#0e3d7e']); L=lambda n:np.load(os.path.join(R,n),allow_pickle=True); J=lambda n:json.load(open(os.path.join(D,n)))
FN=['F1','F2','F3','F4','F5','F6','F7','F8']; CIRC=['F1','F4','F2','F5','F6','F3','F7','F8']
def grid(a,x=False): a.grid(axis='x' if x else 'y',color=GRID,lw=.8); a.set_axisbelow(True); a.tick_params(length=0); [a.spines[s].set_color('#bbbbbb') for s in a.spines]
def cell(z): return ['','N','S','V','F','Q'][z]
def class_dist():
    n={'DS1':[45866,944,3788,415,8],'DS2':[44259,1837,3221,388,7]}; f,A=plt.subplots(1,2,figsize=(6.8,2.7),sharey=True)
    for a,(k,v) in zip(A,n.items()):
        a.barh(range(5),v,color=S1,height=.62); a.set_xscale('log'); a.set_xlim(1,3e5); a.set_yticks(range(5),['N  normal','S  supraventricular','V  ventricular','F  fusion','Q  unknown']); a.set_ylim(4.6,-.6); a.set_title(f'{k}: {sum(v):,} beats',loc='left',fontsize=10,fontweight='bold'); grid(a,True); a.set_xlabel('beats (logarithmic scale)',fontsize=8)
        for i,q in enumerate(v): a.text(q*1.18,i,f'{q:,}  ({100*q/sum(v):.2f} %)',va='center',fontsize=8)
    f.tight_layout(); save(f,'class_distribution')
def rec_dist():
    d=J('dataset_facts.json'); f,A=plt.subplots(1,2,figsize=(6.8,5)); C=dict(N='#cfd6de',S=S2,V=S1,F=S5,Q='#444444')
    for a,k in zip(A,('DS1','DS2')):
        r=sorted(x for x in d if d[x]['set']==k)
        for i,x in enumerate(r):
            t=0
            for c in 'NSVFQ': v=d[x]['aami'].get(c,0); a.barh(i,v,left=t,color=C[c],height=.72); t+=v
            nn=d[x]['aami']; s=' '.join(f'{c}{nn[c]}' for c in 'SVF' if nn.get(c,0)); a.text(t+40,i,s,va='center',fontsize=6.3,color=MUT)
        a.set_yticks(range(len(r)),r,fontsize=7.5); a.invert_yaxis(); a.set_xlim(0,4500); a.set_title(f'{k}, 22 records',loc='left',fontsize=10,fontweight='bold'); grid(a,True); a.set_xlabel('annotated beats',fontsize=8)
    f.legend([plt.Rectangle((0,0),1,1,color=C[c]) for c in 'NSVFQ'],list('NSVFQ'),ncol=5,loc='lower center',frameon=False,fontsize=8.5); f.tight_layout(rect=(0,.04,1,1)); save(f,'record_distribution')
def confusion():
    C=np.array(json.load(open(os.path.join(R,'report_v2.json')))['C']); P=C/C.sum(1,keepdims=True)*100; f,a=plt.subplots(figsize=(5.6,3.7)); a.imshow(P,cmap=SEQ,vmin=0,vmax=100,aspect='auto')
    for i in range(5):
        for j in range(6): a.text(j,i,f'{C[i,j]:,}\n{P[i,j]:.1f} %',ha='center',va='center',fontsize=8,color='white' if P[i,j]>45 else INK)
    a.set_xticks(range(6),['N','S','V','F','Q','no trigger']); a.set_yticks(range(5),[f'{c}  ({n:,})' for c,n in zip('NSVFQ',C.sum(1))]); a.set_xlabel('answer of the system'); a.set_ylabel('annotation'); a.xaxis.tick_top(); a.xaxis.set_label_position('top'); a.tick_params(length=0); [s.set_visible(False) for s in a.spines.values()]; save(f,'confusion_matrix')
def per_class():
    c=json.load(open(os.path.join(R,'report_v2.json')))['cls']; v=dict(Recall=[r[3] for r in c],Precision=[r[4] for r in c],F1=[r[6] for r in c]); f,a=plt.subplots(figsize=(6.4,2.8))
    for i,((k,x),c) in enumerate(zip(v.items(),(S1,S2,S3))):
        p=np.arange(4)+(i-1)*.27; a.bar(p,x,.25,color=c,label=k); [a.text(q,y+1.5,f'{y:.1f}',ha='center',fontsize=7.5) for q,y in zip(p,x)]
    a.set_xticks(range(4),['N  (44,137)','S  (1,834)','V  (3,213)','F  (388)']); a.set_ylim(0,112); a.set_yticks(range(0,101,25)); a.set_ylabel('%'); grid(a); a.legend(frameon=False,ncol=3,loc='upper center',bbox_to_anchor=(.5,1.16),fontsize=8.5); save(f,'per_class')
def per_record():
    T=sorted((r[2],str(r[0]),r[1]) for r in json.load(open(os.path.join(R,'report_v2.json')))['rec']); f,a=plt.subplots(figsize=(6.4,4.2))
    for i,(v,r,n) in enumerate(T): a.plot([0,v],[i,i],color=GRID,lw=2,zorder=1); a.scatter(v,i,s=36,color=S1,zorder=3); a.text(v+1,i,f'{v:.1f}',va='center',fontsize=7.5)
    a.axvline(95.14,color=S2,lw=1.3); a.text(94.6,-1.9,'all beats 95.14 %',color=MUT,fontsize=8,ha='right'); a.set_yticks(range(22),[r for _,r,_ in T],fontsize=7.5); a.set_xlim(40,104); a.set_ylim(-2.6,22); a.set_xlabel('accuracy, %'); grid(a,True); save(f,'per_record')
def chips():
    M=np.array(json.load(open(os.path.join(D,'chips_v2_final.json')))); f,A=plt.subplots(1,2,figsize=(6.8,2.7),gridspec_kw=dict(width_ratios=[1,1.7]))
    rg=np.random.default_rng(3); a=A[0]; a.scatter(rg.uniform(-.12,.12,10),M[:,0],s=34,color=S1,zorder=3); a.axhline(95.14,color=S2,lw=1.3); a.text(.47,95.24,'nominal 95.14',fontsize=7.5,color=MUT,ha='right',va='bottom'); a.plot([-.2,.2],[M[:,0].mean()]*2,color=INK,lw=1.6); a.text(.22,M[:,0].mean(),f'mean {M[:,0].mean():.2f}',fontsize=7.5,va='center'); a.set_xlim(-.5,.5); a.set_xticks([]); a.set_ylim(93.4,95.5); a.set_ylabel('accuracy, %'); grid(a); a=A[1]
    for i,n in enumerate((98.97,33.97,86.87,18.56)): a.scatter(i+rg.uniform(-.12,.12,10),M[:,i+1],s=30,color=S1,zorder=3); a.plot([i-.28,i+.28],[n]*2,color=S2,lw=2); a.plot([i-.2,i+.2],[M[:,i+1].mean()]*2,color=INK,lw=1.4)
    a.set_xticks(range(4),list('NSVF')); a.set_ylabel('recall, %'); a.set_ylim(-3,105); grid(a); a.plot([],[],color=S2,lw=2,label='nominal chip'); a.plot([],[],color=INK,lw=1.4,label='mean of 10'); a.scatter([],[],color=S1,s=30,label='one chip'); a.legend(frameon=False,fontsize=7.5,ncol=3,loc='upper center',bbox_to_anchor=(.5,1.17)); f.tight_layout(); save(f,'ten_chips')
def corners():
    K=['slow\n830 mV','typical\n879 mV','fast\n974 mV']; B=np.array([[93.9,99.5,0,82.07,.52],[95.18,98.85,38.22,86.77,18.56],[77.2,76.92,66.52,96.64,.26]]); F=np.array([[95.17,99.16,34.84,86.43,.26],[95.19,98.78,39.86,87.05,17.78],[95.49,97.42,74.26,90.51,19.59]]); f,A=plt.subplots(1,4,figsize=(6.9,2.6))
    for a,j,t in zip(A,range(4),('Accuracy','Recall N','Recall S','Recall V')):
        for i in range(3): a.plot([i,i],[B[i,j],F[i,j]],color=G,lw=1.4,zorder=1)
        a.scatter(range(3),B[:,j],s=40,color=S2,zorder=3,label='circuit of 27 December'); a.scatter(range(3),F[:,j],s=40,color=S1,zorder=4,label='with matched reference (28 December)'); a.set_xticks(range(3),K,fontsize=7); a.set_title(t,loc='left',fontsize=9.5,fontweight='bold'); a.set_ylim(-4,104); a.set_xlim(-.5,2.5); grid(a); a.tick_params(axis='y',labelsize=7)
        for i in range(3):
            up=F[i,j]>=B[i,j]; near=abs(F[i,j]-B[i,j])<5; a.text(i,F[i,j]+(4 if F[i,j]<93 else -9 if near else 3.2),f'{F[i,j]:.1f}',ha='center',fontsize=6.8); 
            if not near: a.text(i,B[i,j]+(4 if not up else -8.5 if B[i,j]>8 else 4),f'{B[i,j]:.1f}',ha='center',fontsize=6.8,color=MUT)
    h,l=A[0].get_legend_handles_labels(); f.legend(h,l,ncol=2,frameon=False,loc='lower center',fontsize=8); f.tight_layout(rect=(0,.07,1,1)); save(f,'corner_results')
def energy():
    r=L('report_DS2.npz'); al=L('all_DS2.npz'); rr=al['rr']; f,A=plt.subplots(1,2,figsize=(6.8,2.8),gridspec_kw=dict(width_ratios=[1.25,1]))
    a=A[0]; T=np.linspace(.25,2.2,50); a.fill_between(T,15.53*T,color='#cce3fd',lw=0); a.fill_between(T,15.53*T,15.53*T+7.06,color='#fbd3bd',lw=0); a.plot(T,15.53*T,color=S1); a.plot(T,15.53*T+7.06,color=S2); a.text(1.75,11,'always on: 15.53 nW × RR',fontsize=8,ha='center'); a.text(1.6,15.53*1.6+3.4,'classification: 7.06 nJ',fontsize=8,ha='center',rotation=36); a.axvline(.8,color=MUT,lw=1,ls=':'); a.text(.82,40,'0.80 s (75 bpm):\n19.5 nJ',fontsize=7.5,va='top',color=MUT); a.axhline(30,color='#999',lw=.8); a.text(.27,30.5,'goal, upper end',fontsize=7,color=MUT); a.set_xlabel('RR interval, s'); a.set_ylabel('energy per beat, nJ'); a.set_xlim(.25,2.2); a.set_ylim(0,42); grid(a)
    a=A[1]; E=L('energy_v10.npz')['E']; a.hist(E,bins=np.arange(8,42,1),color=S1,rwidth=.88); a.axvline(E.mean(),color=S2,lw=1.4); a.text(E.mean()+.4,a.get_ylim()[1]*.97,f'mean {E.mean():.1f} nJ',fontsize=8,va='top'); a.set_xlabel('energy per triggered beat, nJ'); a.set_ylabel('beats of DS2'); grid(a); f.tight_layout(); save(f,'energy_per_beat')
def energy_bar():
    P=[('Lead 1 amplifier + detector\n+ reference + bias cell',None)]; items=[('Front end at 0.88 V\n(both amplifiers, detector, extractor, reference)',11.45*.7993,S1),('Converter loss\n(clock, switches, start-up bias)',3.93*.7993,'#84b9f3'),('Sleeping classifier',.15*.7993,'#0e3d7e'),('Classification, 2.67 µs awake',7.06,S2)]; f,a=plt.subplots(figsize=(6.6,2.2))
    for i,(n,v,c) in enumerate(items): a.barh(i,v,color=c,height=.6); a.text(v+.12,i,f'{v:.1f} nJ',va='center',fontsize=8.5)
    a.set_yticks(range(4),[i[0] for i in items],fontsize=8); a.invert_yaxis(); a.set_xlim(0,10); a.set_xlabel('energy in an average DS2 beat (RR 0.80 s), nJ from 1.8 V',fontsize=8.5); grid(a,True); save(f,'energy_breakdown')
def feat_box():
    d=J('feature_facts.json')['DS1']; f,A=plt.subplots(2,4,figsize=(6.9,3.7)); 
    for a,k in zip(A.flat,FN):
        for i,c in enumerate('NSVF'):
            q=d[k]['class'][c]['q']; a.plot([i,i],[q[0],q[4]],color='#9aa7b5',lw=1.3); a.add_patch(plt.Rectangle((i-.3,q[1]),.6,q[3]-q[1],fc='#9dc8f7' if c!='N' else '#d5dbe2',ec='none',zorder=2)); a.plot([i-.3,i+.3],[q[2]]*2,color=INK,lw=1.6,zorder=3)
        a.axhline(0,color='#cccccc',lw=.8,zorder=0); a.set_xlim(-.6,3.6); a.set_xticks(range(4),list('NSVF')); a.set_title(k,loc='left',fontsize=9.5,fontweight='bold'); a.tick_params(length=0,labelsize=7.5); [a.spines[s].set_color('#ccc') for s in a.spines]
    [A[i,0].set_ylabel('mV from vcm',fontsize=8) for i in (0,1)]; f.tight_layout(); save(f,'feature_distributions')
def rho():
    d=J('feature_facts.json')['DS1']; f,a=plt.subplots(figsize=(6.4,2.6)); x=np.arange(8); r=[d[k]['rho_raw'] for k in FN]; h=[d[k]['rho_hp'] for k in FN]
    a.bar(x-.18,r,.34,color=G,label='against the Python reference'); a.bar(x+.18,h,.34,color=S1,label='against the reference after an ideal 1.4 Hz high-pass')
    for i in range(8): a.text(i-.18,r[i]-.05,f'{r[i]:.2f}',ha='center',fontsize=7); a.text(i+.18,h[i]-.05,f'{h[i]:.2f}'.replace('0.99','.995').replace('1.00','.995'),ha='center',fontsize=7,color='white')
    a.axhline(.97,color=S2,lw=1.2); a.text(3,.985,'old criterion 0.97',fontsize=7,ha='center',va='bottom',color=MUT); a.set_xticks(x,FN); a.set_ylim(0,1.12); a.set_ylabel('rank correlation, DS1'); grid(a); a.legend(frameon=False,fontsize=8,ncol=2,loc='upper center',bbox_to_anchor=(.5,1.18)); save(f,'feature_correlation')
def scatter():
    z=L('../../../../engineering_reference/data/feature_scatter_DS1.npz'); X,P=z['X'],z['PH']; f,A=plt.subplots(2,4,figsize=(6.9,3.8))
    for a,k in zip(A.flat,FN):
        i=CIRC.index(k); u=P[:,i]*(-1 if k=='F7' else 1); v=X[:,i]
        if k=='F4': v=abs(v); u=abs(u)
        l=np.percentile(u,[.5,99.5]); m=(u>l[0])&(u<l[1]); a.scatter(u[m],v[m],s=1.2,color=S1,alpha=.25,lw=0,rasterized=True); a.set_title(k,loc='left',fontsize=9.5,fontweight='bold'); a.tick_params(length=0,labelsize=6.5); a.set_ylim(*np.percentile(v,[.3,99.7])); [a.spines[s].set_color('#ccc') for s in a.spines]
    f.supxlabel('Python reference after an ideal high-pass (s for F1 and F2, mV at the electrode for the others)',fontsize=8); f.supylabel('circuit model, mV',fontsize=8); f.tight_layout(); save(f,'feature_scatter')
def importance():
    d=J('feature_facts.json')['DS2']; f,A=plt.subplots(1,3,figsize=(6.9,2.6),sharey=True); o=sorted(FN,key=lambda k:d[k]['shuffle'][0])
    for a,j,t in zip(A,(0,2,3),('Accuracy','S recall','V recall')):
        v=[d[k]['shuffle'][j] for k in o]; a.barh(range(8),v,color=S1,height=.62); a.set_yticks(range(8),o); a.invert_yaxis(); a.set_title(t,loc='left',fontsize=9.5,fontweight='bold'); a.set_xlabel('change when shuffled, points',fontsize=7.5); grid(a,True); a.axvline(0,color='#888',lw=.8); m=min(v); a.set_xlim(m*1.35,max(max(v),0)+abs(m)*.18)
        for i,q in enumerate(v): a.text(q-abs(m)*.02 if q<0 else q+abs(m)*.02,i,f'{q:.1f}',va='center',ha='right' if q<0 else 'left',fontsize=7)
    f.tight_layout(); save(f,'feature_importance')
def greedy():
    y=[85.77,90.17,92.42,93.57,94.52,95.22,95.44,95.70,None,None,None,96.06]; x=[i+1 for i,v in enumerate(y) if v]; v=[q for q in y if q]; f,a=plt.subplots(figsize=(6.2,2.6)); a.plot(x[:8],v[:8],color=S1,lw=2,marker='o',ms=6); a.plot([8,12],[95.70,96.06],color=S1,lw=1.4,ls=':',marker='o',ms=6); [a.text(p+.12,q-1.0,f'{q:.2f}',fontsize=7.5,ha='left' if p<8 else 'left') for p,q in zip(x,v)]; a.axvline(8,color=S2,lw=1.2); a.text(7.9,86,'eight features kept',ha='right',fontsize=8,color=MUT); a.set_xlabel('number of features (greedy forward search)'); a.set_ylabel('accuracy on DS2, %'); a.set_xticks(range(1,13)); a.set_ylim(84,97.5); grid(a); save(f,'feature_count')
def ladder():
    T=[('Circuit model, nominal chip','49,579 beats',95.14,None,None),('Classifier on transistors (estimate)','286 beats, weighted',95.19,95.0,95.37),('Circuit model, 10 random chips','10 × 49,579 beats',94.48,93.70,95.20)]; f,a=plt.subplots(figsize=(6.6,1.9))
    for i,(n,m,v,l,h) in enumerate(T):
        if l: a.plot([l,h],[i,i],color=S1,lw=3,alpha=.35,solid_capstyle='round')
        a.scatter(v,i,s=60,color=S1,zorder=3); a.text(v,i-.28,f'{v:.2f}',ha='center',fontsize=8.5)
    a.set_yticks(range(3),[f'{n}\n{m}' for n,m,*_ in T],fontsize=8); a.set_ylim(2.5,-.7); a.set_xlim(92.6,96); a.set_xlabel('DS2 accuracy, %   (bars: sampling limits 95.00 to 95.37; lowest and highest chip)',fontsize=8); grid(a,True); save(f,'evidence_accuracy')
def latency():
    v=L('report_DS2.npz')['L']; v=v*1e3 if v.max()<5 else v; f,a=plt.subplots(figsize=(6.2,2.3)); a.hist(np.clip(v,60,170),bins=np.arange(60,171,1),color=S1); a.set_yscale('log'); a.axvline(np.median(v),color=S2,lw=1.3); a.text(np.median(v)+1.5,1.5e4,f'median {np.median(v):.1f} ms',fontsize=8); a.set_xlabel('answer after the annotated R peak, ms (beats beyond 170 ms are drawn at 170)'); a.set_ylabel('beats (log)'); grid(a); save(f,'latency')
def reram():
    z=L('weights_v2.npz'); v=np.linspace(-.9,.9,300); f,A=plt.subplots(1,2,figsize=(6.8,2.7)); a=A[0]
    for G0,c in ((40,S1),(10,S2),(1,S3)): a.plot(v*1e3,G0*.43*np.sinh(v/.43),color=c,lw=2); a.text(905,G0*.43*np.sinh(.9/.43),f' {G0} µS',fontsize=8,va='center'); a.plot(v*1e3,G0*v,color=c,lw=1,ls=':')
    a.axvspan(-150,150,color='#eef4fb',zorder=0); a.text(0,60,'used range\n±150 mV',ha='center',fontsize=7.5,color=MUT); a.set_xlabel('voltage across the cell, mV'); a.set_ylabel('current, µA'); a.set_xlim(-900,1090); grid(a); a.set_title('Read characteristic (dotted: ideal resistor)',loc='left',fontsize=8.5)
    a=A[1]; g1=np.r_[z['gp'].ravel(),z['gn'].ravel()]*1e6; g2=z['g2'].ravel()*1e6; b=np.arange(0,42,2); h1,h2=np.histogram(g1[g1>.5],b)[0],np.histogram(g2[g2>.5],b)[0]; a.bar(b[:-1]+.55,h1,.85,color=S1,label=f'layer 1: {(g1>.5).sum()} formed of {g1.size}'); a.bar(b[:-1]+1.45,h2,.85,color=S2,label=f'layer 2: {(g2>.5).sum()} formed of {g2.size}'); a.set_xlabel('programmed conductance, µS'); a.set_ylabel('cells'); a.legend(frameon=False,fontsize=8); grid(a); f.tight_layout(); save(f,'reram_cells')
def incart():
    d=np.loadtxt(os.path.join(R,'incart_records.txt')); r=json.load(open(os.path.join(R,'report_v2.json')))['rec']; f,A=plt.subplots(1,2,figsize=(6.8,2.8),gridspec_kw=dict(width_ratios=[1.25,1])); a=A[0]
    for v,c,n in ((np.array([x[2] for x in r]),S2,'DS2, 22 recordings'),(d[:,1],S1,'INCART, 75 recordings')): v=np.sort(v); a.step(v,100*np.arange(1,len(v)+1)/len(v),where='post',color=c,lw=2,label=n)
    a.set_xlim(0,101); a.set_ylim(0,103); a.set_xlabel('accuracy of a recording, %'); a.set_ylabel('recordings at or below, %'); grid(a); a.legend(frameon=False,fontsize=8,loc='upper left')
    a=A[1]; a.scatter(d[:,4],100*d[:,2]/d[:,3],s=22,color=S1,edgecolor='white',lw=.6,zorder=3); a.text(.42,82,'one patient\n(I03, I04, I05)',fontsize=8,color=MUT,va='center'); a.set_xlabel('QRS in lead II, peak to peak, mV'); a.set_ylabel('beats missed, %'); a.set_xlim(0,None); a.set_ylim(-3,100); grid(a); f.tight_layout(); save(f,'incart')
if __name__=='__main__':
    F=[k for k,v in list(globals().items()) if callable(v) and getattr(v,'__module__','')=='__main__' and k not in('grid','cell','L','J')]
    for n in (sys.argv[1:] or F): globals()[n]()
