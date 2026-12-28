"""floorplan of the chip from the drawn blocks (solid) and estimates for the blocks not drawn yet (hatched). Writes floorplan.png and prints the area table"""
import json,os,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
H=os.path.dirname(os.path.abspath(__file__)); sz=lambda n:(lambda q:(q['w'],q['h']))(json.load(open(f'{H}/{n}_nets.json')))
fe1,fe2,det,fx,ref,bi,wt=[sz(n) for n in('fe9','fe2','rpeak_detector_v9','fxcore','iref9','bias9','wta')]
P=80; ox=oy=130; g=20; B=[]
def put(n,x,y,wh,drawn,t): B.append((n,ox+x,oy+y,*wh,drawn,t))
# left column: inputs and amplifiers; middle: extractor; right: detector, then classifier and converter
put('Amplifier lead 1',0,0,fe1,1,'fe9'); put('Amplifier lead 2',0,fe1[1]+g,fe2,1,'fe2'); x=fe1[0]+g
put('Feature extractor',x,0,fx,1,'fxcore'); x2=x+fx[0]+g; put('R-peak detector',x2,0,det,1,'detector'); y=det[1]+g
put('Bias reference',x2,y,ref,1,'iref9'); put('Bias cell',x2+ref[0]+g,y,bi,1,'bias9'); y+=ref[1]+g
put('Classifier: drivers, neurons,\nresistors (estimate)',x2,y,(510,430),0,'cls'); put('ReRAM\narray 1',x2+45,y+20,(83,65),1,'xbar1'); put('Array 2',x2+165,y+20,(10,217),1,'xbar2'); put('Decision',x2+215,y+20,wt,1,'wta')
put('Converter 1.8 to 0.88 V, 200 pF (estimate)',x,fx[1]+g,(fx[0],y+430-fx[1]-g),0,'conv')
W=max(b[1]+b[3] for b in B)+130; Hh=max(b[2]+b[4] for b in B)+130
fig,ax=plt.subplots(figsize=(9.5,9.5*Hh/W+.5)); ink,mu,bl='#191919','#666666','#257de0'
ax.add_patch(plt.Rectangle((0,0),W,Hh,fc='white',ec=ink,lw=1.2))
for n,a,b,w,h,d,t in B:
    small=t in('xbar1','xbar2','wta'); ax.add_patch(plt.Rectangle((a,b),w,h,fc='#cfe2f8' if d else '#f4f4f4',ec=bl if d else mu,lw=1.1,hatch=None if d else '//',alpha=1,zorder=3 if small else 2)); 
    if t=='cls': ax.text(a+w-8,b+h-60,n,ha='right',va='center',fontsize=8.5,color=ink,zorder=5,bbox=dict(fc='white',ec='none',pad=2)); continue
    if small: ax.annotate(n.replace('\n',' '),(a+w/2,b+h),(a+w/2,b+h+{'xbar1':50,'xbar2':14,'wta':40}[t]),ha='center',fontsize=7,color=ink,zorder=5,arrowprops=dict(arrowstyle='-',color=mu,lw=.6)); continue
    ax.text(a+w/2,b+h/2,n+(f'\n{w:.0f} x {h:.0f} µm' if d else ''),ha='center',va='center',fontsize=8 if w>200 else 6.5,color=ink,zorder=5,bbox=None if d else dict(fc='white',ec='none',pad=2))
L=['IN1+','IN1−','IN2+','IN2−','GND']; R=['N','S','V','F','Q']; T=['VDD\n1.8 V','C\n20 nF','GND']; Bt=['b0','b1','b2','b3','test 1','test 2']
def pads(names,f):
    for i,n in enumerate(names): x,y=f(i,len(names)); ax.add_patch(plt.Rectangle((x-P/2,y-P/2),P,P,fc='#e6e6e6',ec=mu,lw=.8)); ax.text(x,y,n,ha='center',va='center',fontsize=5.6,color=ink)
pads(L,lambda i,n:(60,Hh*(i+1)/(n+1))); pads(R,lambda i,n:(W-60,Hh*(i+1)/(n+1))); pads(T,lambda i,n:(W*(i+1)/(n+1),Hh-60)); pads(Bt,lambda i,n:(W*(i+1)/(n+1),60))
ax.set_xlim(-10,W+10); ax.set_ylim(-10,Hh+10); ax.set_aspect('equal'); ax.axis('off'); ax.set_title(f'Floorplan, {W/1000:.2f} x {Hh/1000:.2f} mm: blue = drawn and checked, hatched = estimate',fontsize=10,color=ink,loc='left'); fig.savefig(f'{H}/floorplan.png',dpi=170,bbox_inches='tight')
s=sum(w*h for n,a,b,w,h,d,t in B if d and t not in('xbar1','xbar2','wta'))+sum(b[3]*b[4] for b in B if b[6] in('xbar1','xbar2','wta')); print(f'drawn blocks {s*1e-6:.2f} mm2, chip with pads {W/1000:.2f} x {Hh/1000:.2f} = {W*Hh*1e-6:.2f} mm2')
for b in B: print(f'  {b[6]:9s} {b[3]:.0f} x {b[4]:.0f} um = {b[3]*b[4]*1e-6:.4f} mm2','drawn' if b[5] else 'estimate')
