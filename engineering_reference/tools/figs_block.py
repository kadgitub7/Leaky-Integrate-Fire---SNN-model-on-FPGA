"""Block and flow diagrams. python figs_block.py [name ...]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sch import *
def system():
    f,a=fig(7.2,4.55,(0,18),(0,11.4)); a.add_patch(plt.Rectangle((2.1,.9),14.1,9.9,fc='none',ec='#999',ls='--',lw=1)); txt(a,2.3,10.5,'ecg_system (one netlist, SKY130)',8,MUT,ha='left')
    box(a,3,8.2,2.6,1.3,'Amplifier fe9\ngain 114'); box(a,3,5.6,2.6,1.3,'Amplifier fe2\ngain 95'); box(a,7,8.2,2.9,1.3,'R-peak detector\nrpeak_detector_v10',WARM,ORG); box(a,7,4.6,2.9,2.6,'Feature extractor\nfxcore\n8 switched-\ncapacitor features'); box(a,11.4,4.6,3.9,2.6,'Classifier\n8 input stages, 18 row lines\n8–64–5 ReRAM crossbars\nwinner-take-all, latches',GRF,GRN)
    box(a,3,1.6,3.2,1.4,'Converter halver\n1.8 V → 0.88 V',GRY,MUT); box(a,7,1.6,2.9,1.4,'Reference iref9\n+ bias9',GRY,MUT); box(a,11.4,1.6,3.9,1.4,'Sequencer seq + power gate\n(inside the classifier)',GRF,GRN)
    arr(a,(.6,8.85),(3,8.85)); txt(a,.55,9.2,'lead 1 (MLII)\n±few mV',7.5,ha='left',va='bottom'); arr(a,(.6,6.25),(3,6.25)); txt(a,.55,6.6,'lead 2 (V1)\n±few mV',7.5,ha='left',va='bottom')
    arr(a,(5.6,8.85),(7,8.85),s='ecg1',so=(0,.22)); arr(a,(6.2,8.85),(6.2,6.6),(7,6.6)); dot(a,6.2,8.85); arr(a,(5.6,6.0),(7,6.0),s='ecg2',so=(-.1,-.22)); arr(a,(8.45,8.2),(8.45,7.2),s='FIRE',so=(.5,.0))
    arr(a,(9.9,6.4),(11.4,6.4),s='F1…F8',so=(0,.2)); arr(a,(9.9,5.75),(11.4,5.75),s='vcm',so=(0,.2)); arr(a,(9.9,5.1),(11.4,5.1),s='go',so=(0,.2)); arr(a,(15.3,5.9),(17.6,5.9)); txt(a,16.35,6.25,'y0…y4',7.5,MUT,ha='left',va='bottom'); txt(a,16.35,5.55,'N S V F Q\none line high\n(0 / 1.8 V)',7.5,ha='left',va='top')
    arr(a,(13.35,3),(13.35,4.6),s='en, stb, vdd',so=(.95,0)); arr(a,(11.4,4.0),(9.0,4.0),(9.0,4.6)); txt(a,10.2,4.18,'en (holds F3, F4)',7,MUT); line(a,(11.4,4.0),(13.35,4.0)); dot(a,13.35,4.0)
    arr(a,(.6,2.3),(3,2.3)); txt(a,.55,2.65,'1.8 V',8,ha='left',va='bottom'); arr(a,(6.2,2.05),(7,2.05),s='v09',so=(0,.18)); line(a,(4.6,3),(4.6,4.0),(6.6,4.0),lw=1,c=MUT); txt(a,5.4,4.18,'v09 to all front-end blocks',7,MUT); line(a,(8.45,3),(8.45,3.55),lw=1,c=MUT); txt(a,8.6,3.4,'vb (95 pA) to all blocks',7,MUT,ha='left'); line(a,(1.4,2.3),(1.4,1.2),(13.35,1.2),(13.35,1.6)); dot(a,1.4,2.3); txt(a,9.6,1.35,'1.8 V',7,MUT)
    cap(a,1.0,.55,'',False,l=.4); line(a,(1.0,.95),(1.0,1.0)); gnd(a,1.0,.15); txt(a,1.4,.5,'20 nF off chip, at v09',7.5,MUT,ha='left'); save(f,'system_block')
def flow(n,w,h,rows,wide=2.6):
    pass
def preprocessing():
    f,a=fig(7.0,4.4,(0,17.5),(0,11)); S=[('MIT-BIH record','48 records, 2 leads, 360 Hz\n11 bit, 30 min each',GRY,MUT),('Record selection','drop 4 paced records;\nfixed DS1 / DS2 lists',GRY,MUT),('Lead assignment','MLII → lead 1, other → lead 2\n(record 114: swapped)',GRY,MUT),('Convert to millivolts','(code − offset) / 200',GRY,MUT),('Upsample to 1440 Hz','cubic interpolation',FILL,BLUE),('Add electrode noise','11 µV rms lead 1,\n15.4 µV rms lead 2',FILL,BLUE),('Amplifier model','gain, band, compression\n(fitted to transistors)',FILL,BLUE),('Detector model','FIRE times, one chip offset;\nfirst 3 s ignored',WARM,ORG),('Match to annotations','nearest beat within 150 ms;\nAAMI class N S V F Q',WARM,ORG),('Feature recursions','high-pass, follower,\ncharge sharing, delays',GRF,GRN),('Scale to the input range','x = 4 (X − c) / h, limited to ±4;\nF4 rectified',GRF,GRN),('Classifier chip model','train on DS1, 16 epochs;\nscore DS2 once',GRF,GRN)]
    for i,(t,s,fc,ec) in enumerate(S):
        r,c=divmod(i,4); c=c if r%2==0 else 3-c; x=.2+c*4.35; y=8.0-r*3.6; box(a,x,y,3.75,2.3,'',fc,ec); txt(a,x+1.87,y+1.72,t,8.5,fontweight='bold'); txt(a,x+1.87,y+.82,s,7.2,MUT,linespacing=1.3)
        if i<11:
            if i%4==3: arr(a,(x+1.87,y),(x+1.87,y-1.3))
            elif r%2==0: arr(a,(x+3.75,y+1.15),(x+4.35,y+1.15))
            else: arr(a,(x,y+1.15),(x-.6,y+1.15))
    save(f,'preprocessing_flow')
def frontend():
    f,a=fig(7.2,5.0,(0,19),(0,13.2)); box(a,.9,10.4,2.4,1.3,'fe9\n×114, 0.6–178 Hz'); box(a,.9,6.9,2.4,1.3,'fe2\n×95'); [arr(a,(0,y),(.9,y)) for y in (11.05,7.55)]; txt(a,0,11.35,'lead 1',7.5,ha='left'); txt(a,0,7.85,'lead 2',7.5,ha='left')
    [ (box(a,4.3,y,2.6,1.3,'high-pass 1.4 Hz\n+ follower'),arr(a,(3.3,y+.65),(4.3,y+.65))) for y in (10.4,6.9)]; box(a,4.3,12.05,2.6,.95,'R-peak detector',WARM,ORG); arr(a,(3.8,11.05),(3.8,12.5),(4.3,12.5)); dot(a,3.8,11.05); txt(a,7.4,11.3,'e0',8,BLUE); txt(a,7.3,7.8,'e1',8,BLUE)
    F=[(11.45,'F8  lead 1 at R','1 switch, 6 pF hold'),(10.15,'F3  R amplitude − last beat','1 pF difference capacitor'),(8.85,'F7  R+14 → R+60 ms','2 pF hold, 1 pF difference'),(7.55,'F6  lead 1 at R+120 ms','2 pF hold'),(6.25,'F5  P wave − baseline','10 × 4 pF ring memory, 2 pF'),(4.95,'F4  lead 2 at R − last beat','1 pF difference capacitor'),(3.65,'F1  RR − running average','2 pF difference, 30 pF average'),(2.35,'F2  RR − last RR','1 pF difference capacitor')]; X=10.2
    for y,t,s in F: box(a,X,y,4.9,1.1,''); txt(a,X+.2,y+.73,t,8.2,ha='left',fontweight='bold'); txt(a,X+.2,y+.33,s,7.2,MUT,ha='left'); arr(a,(X+4.9,y+.55),(17.1,y+.55)); txt(a,16.2,y+.75,{'F8':'f7','F3':'f5','F7':'f6','F6':'f4','F5':'f3','F4':'f1','F1':'f0','F2':'f2'}[t[:2]],7.5,MUT)
    line(a,(6.9,11.05),(8.3,11.05)); line(a,(8.3,12.0),(8.3,6.8)); [arr(a,(8.3,y),(X,y)) for y in (12.0,10.7,9.4,8.1,6.8)]; dot(a,8.3,11.05); line(a,(6.9,7.55),(7.7,7.55),(7.7,5.5)); arr(a,(7.7,5.5),(X,5.5))
    box(a,4.3,3.55,2.6,1.35,'interval timer\n1/3 unit current\ninto 61.5 pF'); line(a,(6.9,4.2),(8.3,4.2)); arr(a,(8.3,4.2),(X,4.2)); arr(a,(8.3,4.2),(8.3,2.9),(X,2.9)); dot(a,8.3,4.2); txt(a,7.6,4.4,'rr',8,BLUE)
    box(a,.9,.3,14.2,1.25,'Sequence: busy latch → delay cells +14, +60, +120 ms → go\nring clock ≈ 24 ms;  sample, update and track pulses',WARM,ORG); box(a,17.1,2.35,1.2,10.2,'to the\nclassi-\nfier',GRF,GRN); arr(a,(2.1,3.4),(2.1,1.55)); txt(a,2.1,3.6,'FIRE',8,ORG); arr(a,(15.1,.92),(17.7,.92),(17.7,2.35)); txt(a,16.2,1.12,'go',8,ORG); save(f,'frontend_block')
def sampling():
    f,a=plt.subplots(figsize=(6.9,3.0)); import numpy as np; t=np.linspace(-260,200,2000); g=lambda m,s,h:h*np.exp(-.5*((t-m)/s)**2); y=g(-131,18,.16)+g(-16,5,-.12)+g(0,8,1)+g(17,7,-.28)+g(170,38,.28); a.plot(t,y,color='#8aa0b8',lw=1.8); M=[(-201,'baseline\n≈ −201','F5 −'),(-131,'P wave\n≈ −131','F5 +'),(3,'FIRE\n+3','F8, F3, F4'),(17,'+14','F7 start'),(63,'     +60','F7 end'),(123,'+120','F6, go')]
    for i,(x,l,k) in enumerate(M): v=np.interp(x,t,y); a.scatter(x,v,s=38,color=S,zorder=3) if (S:=ORG) else 0; a.plot([x,x],[-.5,v],color=GRID,lw=1,zorder=0); q={3:-9,17:8}.get(x,0); a.text(x+q,-.56,l,ha='center' if not q else 'right' if q<0 else 'left',va='top',fontsize=7.5); a.text(x+(9 if x in(3,17) else 0),v+(.10 if x not in(3,17) else .02),k,ha='left' if x in(3,17) else 'center',fontsize=8,fontweight='bold')
    a.set_ylim(-.95,1.2); a.set_yticks([]); a.set_xlabel('time after the R peak, ms   (sketch of a beat, not a recording)',fontsize=7.5); [a.spines[s].set_visible(False) for s in ('left',)]; a.tick_params(length=0,labelsize=7.5); save(f,'sampling_timing')
def mlp():
    f,a=fig(6.8,3.9,(0,17),(0,10)); I=['F1','F4','F2','F5','F6','F3','F7','F8','bias']; yi=[9.2-i*1.0 for i in range(9)]; yh=[9.2-i*1.33 for i in range(7)]; yo=[8.2-i*1.45 for i in range(5)]
    for y in yi: [line(a,(3.2,y),(8,q),c='#c9d7e8',lw=.5,z=0) for q in yh if q!=yh[4]]
    for y in yh:
        if y!=yh[4]: [line(a,(8.6,y),(13.2,q),c='#d9e6d9',lw=.6,z=0) for q in yo]
    line(a,(8.6,.45),(8.9,.45),c='#d9e6d9',lw=.6,z=0); [line(a,(8.6,.4),(13.2,q),c='#d9e6d9',lw=.6,z=0) for q in yo]
    for n,y in zip(I,yi): a.add_patch(Circle((2.9,y),.33,fc=FILL if n!='bias' else GRY,ec=BLUE if n!='bias' else MUT,zorder=3)); txt(a,2.9,y,n if n!='bias' else 'b',7.5)
    for i,y in enumerate(yh):
        if i==4: txt(a,8.3,y,'· · ·',13,rotation=90); continue
        a.add_patch(Circle((8.3,y),.33,fc=WARM,ec=ORG,zorder=3)); txt(a,8.3,y,['1','2','3','4','','63','64'][i],7.5)
    a.add_patch(Circle((8.3,.4),.3,fc=GRY,ec=MUT,zorder=3)); txt(a,8.3,.4,'b',7.5)
    for n,y in zip('NSVFQ',yo): a.add_patch(Circle((13.5,y),.36,fc=GRF,ec=GRN,zorder=3)); txt(a,13.5,y,n,8.5); arr(a,(13.86,y),(14.6,y))
    box(a,14.6,yo[4]-.4,1.9,yo[0]-yo[4]+.8,'largest\ncurrent\nwins',GRY,MUT); txt(a,5.5,9.75,'9 × 64 signed weights\n1,152 cells in pairs',7.5,MUT); txt(a,11,9.75,'65 × 5 weights ≥ 0\n325 cells',7.5,MUT); txt(a,8.3,9.85,'ReLU',8); save(f,'mlp')
def signal_flow():
    f,a=fig(7.2,2.9,(0,20),(0,8)); X=[(.2,2.9,'Feature pin\nf0…f7','voltage on a\n1–8 pF capacitor'),(3.6,2.9,'Buffer +\ntwo inverters','±150 mV around\n0.30 V'),(7.0,2.9,'Crossbar 1\n18 rows × 64','current sum\nper column'),(10.4,2.9,'64 neurons','0.30 V + 40 kΩ × I,\nnever below 0.30 V'),(13.8,2.9,'Crossbar 2\n65 rows × 5','current sum\nper class'),(17.2,2.6,'Sinks, WTA,\nlatch','one line at 1.8 V')]
    for i,(x,w,t,s) in enumerate(X): box(a,x,4.2,w,1.9,t,FILL if i<2 else GRF if i in(2,4) else WARM,BLUE if i<2 else GRN if i in(2,4) else ORG,8.5); txt(a,x+w/2,3.4,s,7.3,MUT); i<5 and arr(a,(x+w,5.15),(X[i+1][0],5.15))
    for x,s in ((1.65,'V'),(5.05,'V'),(8.45,'V → I'),(11.85,'I → V'),(15.25,'V → I'),(18.5,'I → logic')): txt(a,x,6.5,s,8,ORG)
    a.add_patch(plt.Rectangle((3.4,.9),16.5,.9,fc=GRY,ec=MUT,lw=1)); txt(a,11.6,1.35,'Sequencer: power on at go  →  settle about 2.5 µs  →  strobe the latches  →  power off at 2.67 µs',8); [arr(a,(x,1.8),(x,2.7),c=MUT,lw=1) for x in (5.05,8.45,11.85,15.25,18.5)]; save(f,'classifier_flow')
def evidence():
    f,a=fig(7.0,3.6,(0,18),(0,9.2)); R_=[('Every beat','49,579 DS2 beats','Circuit model fitted to transistor runs','Statistics: accuracy, recall, energy',9.0,FILL,BLUE),('Random beats','286 beats, classifier on transistors\n47 beats, front end on transistors too','Is the model right about decisions?','Bounds the model error',7.2,WARM,ORG),('Simulated chips','10 chips × 49,579 beats','Random mismatch and ReRAM spread, in the model','Spread between chips',5.6,FILL,BLUE),('Complete netlist','4 beats, every device in one run','Do the blocks work together?','Function, supply, timing — no statistics',4.0,GRF,GRN)]
    for i,(t,s,q,u,w,fc,ec) in enumerate(R_): y=7.0-i*2.15; box(a,.2,y,5.7,1.75,'',fc,ec); txt(a,.45,y+1.3,t,9,ha='left',fontweight='bold'); txt(a,.45,y+.6,s,7.4,MUT,ha='left',linespacing=1.2); arr(a,(5.9,y+.87),(6.7,y+.87)); txt(a,6.95,y+1.15,q,8.2,ha='left'); txt(a,6.95,y+.6,u,7.8,MUT,ha='left')
    save(f,'evidence_levels')
def layout_():
    from PIL import Image; import shutil; s=os.path.join(HERE,'..','..','experiments','Complete_imp','layout','floorplan.png'); shutil.copy(s,os.path.join(FIG,'floorplan.png')); print('floorplan')
def history():
    f,a=fig(7.2,1.75,(0,20),(1.9,6.6)); E=[('30 Aug–Nov','Spiking network,\n16 software features\n91.9 % on DS2'),('Nov','8 features, 8-64-5,\nReRAM as resistors\nclaims withdrawn'),('23 Dec','Audit; classifier_v2\non PDK devices\n94.34 %'),('24 Dec','Switched-capacitor\nextractor, ideal trigger\n95.14 %'),('26–27 Dec','Real detector, all\nbeats, one netlist\n95.17 %'),('28 Dec','Corners, matched\nreference, layout\nfirst pass')]
    line(a,(.3,5.2),(19.7,5.2),c=MUT,lw=1.5)
    for i,(d,s) in enumerate(E): x=1.7+i*3.32; a.add_patch(Circle((x,5.2),.17,fc=BLUE if i>1 else '#b9b9b9',ec='none',zorder=4)); txt(a,x,6.0,d,8.5,fontweight='bold'); txt(a,x,3.2,s,7.6,linespacing=1.35)
    save(f,'project_history')
if __name__=='__main__':
    F=[system,preprocessing,frontend,sampling,mlp,signal_flow,evidence,layout_,history]
    for g in F:
        if len(sys.argv)<2 or g.__name__ in sys.argv[1:]: g()
