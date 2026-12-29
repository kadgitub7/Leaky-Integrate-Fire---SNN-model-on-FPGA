"""Drawing helpers for schematics and block diagrams (matplotlib). Unit: 1 = roughly the height of a transistor."""
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import FancyBboxPatch,Circle,Polygon,Arc; import os
INK='#191919'; MUT='#666666'; BLUE='#257de0'; ORG='#d9730d'; GRN='#2f8f5b'; RED='#c4473a'; VIO='#7b5cc4'; GRID='#e6e6e6'; FILL='#eef4fb'; WARM='#fdf1e4'; GRY='#f4f4f2'; GRF='#e9f5ee'
HERE=os.path.dirname(os.path.abspath(__file__)); FIG=os.path.join(HERE,'..','figures'); plt.rcParams.update({'font.family':'Segoe UI','font.size':9,'axes.edgecolor':'#999','axes.labelcolor':INK,'xtick.color':MUT,'ytick.color':MUT,'text.color':INK,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':False,'svg.fonttype':'none'})
def fig(w,h,xl,yl,k=1):
    f=plt.figure(figsize=(w,h)); a=f.add_axes([0,0,1,1]); a.set_xlim(*xl); a.set_ylim(*yl); a.set_aspect('equal'); a.axis('off'); return f,a
def save(f,n): f.savefig(os.path.join(FIG,n+'.png'),dpi=200,facecolor='white',bbox_inches='tight',pad_inches=.08); plt.close(f); print(n)
def line(a,*p,c=INK,lw=1.2,ls='-',z=2): a.plot([q[0] for q in p],[q[1] for q in p],color=c,lw=lw,ls=ls,solid_capstyle='round',solid_joinstyle='round',zorder=z)
def dot(a,x,y,c=INK): a.add_patch(Circle((x,y),.055,color=c,zorder=4))
def txt(a,x,y,s,size=8.5,c=INK,ha='center',va='center',**k): a.text(x,y,s,fontsize=size,color=c,ha=ha,va=va,zorder=5,**k)
def nmos(a,x,y,name='',wl='',g='',side=1,p=False,gl=.55,body=False):
    """channel at (x,y): returns drain/source/gate positions. side=1: gate on the left; p=True: PFET (source on top)"""
    s=side; line(a,(x,y+.55),(x,y+.28),(x-s*.22,y+.28)); line(a,(x,y-.55),(x,y-.28),(x-s*.22,y-.28)); line(a,(x-s*.22,y+.36),(x-s*.22,y-.36),lw=1.6); line(a,(x-s*.32,y+.3),(x-s*.32,y-.3),lw=1.6)
    if p: a.add_patch(Circle((x-s*.39,y),.065,fill=False,ec=INK,lw=1.1,zorder=3)); line(a,(x-s*.455,y),(x-s*gl,y))
    else: line(a,(x-s*.32,y),(x-s*gl,y))
    q=y+.28 if p else y-.28; d=-1 if p else 1; X=x-s*.11; a.add_patch(Polygon([[x-s*.02,q],[x-s*.14,q+.07],[x-s*.14,q-.07]] if not p else [[x-s*.2,q],[x-s*.08,q+.07],[x-s*.08,q-.07]],color=INK,zorder=3))
    if name: txt(a,x+s*.1,y+.13 if wl else y,name,8,ha='left' if s>0 else 'right')
    if wl: txt(a,x+s*.1,y-.13,wl,7,MUT,ha='left' if s>0 else 'right')
    if g: txt(a,x-s*(gl+.06),y,g,8,BLUE,ha='right' if s>0 else 'left')
    return dict(t=(x,y+.55),b=(x,y-.55),g=(x-s*gl,y))
def cap(a,x,y,name='',h=True,l=.45,s=.28,lab=None,c=INK):
    if h: line(a,(x-l,y),(x-.07,y),c=c); line(a,(x+.07,y),(x+l,y),c=c); line(a,(x-.07,y-s),(x-.07,y+s),lw=1.8,c=c); line(a,(x+.07,y-s),(x+.07,y+s),lw=1.8,c=c); name and txt(a,x,y+s+.16,name,8)
    else: line(a,(x,y+l),(x,y+.07),c=c); line(a,(x,y-.07),(x,y-l),c=c); line(a,(x-s,y+.07),(x+s,y+.07),lw=1.8,c=c); line(a,(x-s,y-.07),(x+s,y-.07),lw=1.8,c=c); name and txt(a,x+s+.08,y,name,8,ha='left')
def res(a,x,y,name='',h=True,l=.55,rr=False,c=INK):
    import numpy as np; z=[(-.3,0),(-.25,.11),(-.15,-.11),(-.05,.11),(.05,-.11),(.15,.11),(.25,-.11),(.3,0)]
    if rr: a.add_patch(plt.Rectangle((x-.3,y-.13) if h else (x-.13,y-.3),.6 if h else .26,.26 if h else .6,fc=WARM,ec=ORG,lw=1.3,zorder=3)); z=[(-.3,0),(.3,0)]
    P=[(-l,0)]+z+[(l,0)]; Q=[(x+u,y+v) if h else (x+v,y-u) for u,v in P]
    if rr: line(a,Q[0],Q[1],c=c); line(a,Q[-2],Q[-1],c=c)
    else: line(a,*Q,c=c)
    name and (txt(a,x,y+.27,name,8) if h else txt(a,x+.2,y,name,8,ha='left'))
def gnd(a,x,y): line(a,(x,y),(x,y-.12)); line(a,(x-.16,y-.12),(x+.16,y-.12),lw=1.6); line(a,(x-.1,y-.18),(x+.1,y-.18)); line(a,(x-.04,y-.24),(x+.04,y-.24))
def vdd(a,x,y,n='VDD'): line(a,(x,y),(x,y+.1)); line(a,(x-.17,y+.1),(x+.17,y+.1),lw=1.6); txt(a,x,y+.24,n,7.5,MUT)
def sw(a,x,y,name='',l=.45,clk='',c=INK):
    line(a,(x-l,y),(x-.2,y),c=c); line(a,(x+.2,y),(x+l,y),c=c); line(a,(x-.2,y),(x+.17,y+.2),c=c); [a.add_patch(Circle((q,y),.04,fc='white',ec=c,zorder=4)) for q in (x-.2,x+.2)]; name and txt(a,x,y-.17,name,7.5,MUT); clk and txt(a,x,y+.32,clk,8,ORG)
def ota(a,x,y,name='',w=.95,h=1.0,pos='+',neg='−',flip=False):
    a.add_patch(Polygon([[x,y+h/2],[x,y-h/2],[x+w,y]],fc=FILL,ec=INK,lw=1.2,zorder=3)); u,v=(neg,pos) if flip else (pos,neg); txt(a,x+.12,y+h*.24,u,9); txt(a,x+.12,y-h*.24,v,9); name and txt(a,x+w*.42,y,name,7.5); return dict(u=(x,y+h*.24),d=(x,y-h*.24),o=(x+w,y))
def box(a,x,y,w,h,s,fc=FILL,ec=BLUE,size=8.5,c=INK,lw=1.2,bold=False,va='center'):
    a.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0,rounding_size=.08',fc=fc,ec=ec,lw=lw,zorder=2)); txt(a,x+w/2,y+h/2,s,size,c,fontweight='bold' if bold else 'normal',linespacing=1.25)
def arr(a,*p,c=INK,lw=1.3,s='',so=(0,.14),size=7.5,ls='-'):
    if len(p)>2: line(a,*p[:-1],c=c,lw=lw,ls=ls)
    a.annotate('',xy=p[-1],xytext=p[-2],arrowprops=dict(arrowstyle='-|>,head_width=.18,head_length=.32',color=c,lw=lw,ls=ls,shrinkA=0,shrinkB=0),zorder=3)
    if s: i=len(p)//2; txt(a,(p[i-1][0]+p[i][0])/2+so[0],(p[i-1][1]+p[i][1])/2+so[1],s,size,MUT)
