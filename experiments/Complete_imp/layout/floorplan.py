"""picture of the drawn and connected core (assemble_core.py): blocks solid, the routed wires in colour, and what is still an estimate: the assembly of the programming circuit and the pad ring. Writes floorplan.png and prints the area table"""
import json,os,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.collections import PatchCollection; from pinreach import load
H=os.path.dirname(os.path.abspath(__file__)); C=json.load(open(f'{H}/core15_nets.json')); PAD=130; P=80; ink,mu,bl='#191919','#666666','#257de0'
NM=dict(cls='Classifier\n(both ReRAM arrays, drivers,\nneurons, decision, sequence)',fx='Feature\nextractor',det='R-peak detector',fe9='Amplifier lead 1',fe2='Amplifier lead 2',conv='Converter\n1.8 to\n0.88 V',iref='Bias reference',bias='Bias cell',vbd='')
W,Hh=C['w']+2*PAD,C['h']+2*PAD; fig,ax=plt.subplots(figsize=(6.6,6.6*Hh/W*.98)); ax.add_patch(plt.Rectangle((0,0),W,Hh,fc='white',ec=ink,lw=1.2)); ax.add_patch(plt.Rectangle((PAD,PAD),C['w'],C['h'],fc='none',ec=mu,lw=.8,ls='--')); s=0; tab=[]
for k,(n,dx,dy) in C['place'].items():
    R,_,_=load(f'{H}/{n}'); q=[z for ly,v in R.items() for z in v]; a,b,c,d=min(z[0] for z in q)/200+dx,min(z[1] for z in q)/200+dy,max(z[2] for z in q)/200+dx,max(z[3] for z in q)/200+dy; w,h=c-a,d-b; s+=w*h; tab.append((n,w,h))
    ax.add_patch(plt.Rectangle((PAD+a,PAD+b),w,h,fc='#cfe2f8',ec=bl,lw=1.1)); ax.text(PAD+(a+c)/2,PAD+(b+d)/2,NM[k]+(f'\n{w:.0f} x {h:.0f} µm' if NM[k] else ''),ha='center',va='center',fontsize=8 if w>250 else 6.3,color=ink,zorder=5)
R,_,_=load(f'{H}/core15')
for ly,col in(('metal3','#c2571a'),('metal4','#5b3fa0')): ax.add_collection(PatchCollection([plt.Rectangle((PAD+z[0]/200,PAD+z[1]/200),(z[2]-z[0])/200,(z[3]-z[1])/200) for z in R[ly]],fc=col,ec=col,lw=.5,zorder=4))
px,py,pw,ph=962,20,195,655; ax.add_patch(plt.Rectangle((PAD+px,PAD+py),pw,ph,fc='#f4f4f4',ec=mu,lw=1,hatch='//')); ax.text(PAD+px+pw/2,PAD+py+ph/2,'Programming\ncircuit\n(cells drawn,\nassembly\nestimated)',ha='center',va='center',fontsize=6.5,color=ink,zorder=5,bbox=dict(fc='white',ec='none',pad=2))
def pads(names,f):
    for i,n in enumerate(names): x,y=f(i,len(names)); ax.add_patch(plt.Rectangle((x-P/2,y-P/2),P,P,fc='#e6e6e6',ec=mu,lw=.8)); ax.text(x,y,n,ha='center',va='center',fontsize=5.4,color=ink)
pads(['IN1+','IN1−','IN2+','IN2−','test 1','test 2'],lambda i,n:(W*(i+1)/(n+1),Hh-60)); pads(['N','S','V','F','Q'],lambda i,n:(60,Hh*(i+1)/(n+1))); pads(['b0','b1','b2','b3','VDD\n1.8 V','GND','C\n20 nF'],lambda i,n:(W-60,Hh*(n-i)/(n+1))); pads(['PROG','CK','D','VPP','VWL','VREG','RS RU\nCS'],lambda i,n:(W*(i+1)/(n+1),60))
ax.set_xlim(-10,W+10); ax.set_ylim(-10,Hh+10); ax.set_aspect('equal'); ax.axis('off'); ax.set_title('Drawn, connected and checked: blue blocks and the wires between them.\nEstimates: hatched area and pads',fontsize=8.5,color=ink,loc='left'); fig.savefig(f'{H}/floorplan.png',dpi=170,bbox_inches='tight')
print(f'blocks {s*1e-6:.2f} mm2, connected core {C["w"]:.0f} x {C["h"]:.0f} um = {C["w"]*C["h"]*1e-6:.2f} mm2, chip with pads {W/1000:.2f} x {Hh/1000:.2f} mm = {W*Hh*1e-6:.2f} mm2 (estimate)')
for n,w,h in tab: print(f'  {n:20s} {w:.0f} x {h:.0f} um = {w*h*1e-6:.4f} mm2')
