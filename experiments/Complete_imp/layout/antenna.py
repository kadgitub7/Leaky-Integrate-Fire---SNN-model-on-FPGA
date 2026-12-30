"""antenna rule on the drawing (Magic's own command reported nothing even for a layout made wrong on purpose). While a metal layer is etched, every piece of it that hangs on a transistor gate but on no diffusion yet collects charge. For each layer: side area of the metal of such a piece / gate area, limit 400 (metal 1 to 4), 75 (local interconnect), 50 (poly), from the SKY130 rules in the Magic technology file.
Edges of overlapping rectangles are counted twice, so the numbers are upper bounds. usage: antenna.py core11 [fix] | antenna.py test   (fix adds tie-down diffusions to the block drawings; run it after the blocks and the core are drawn)"""
import sys,json,numpy as np,numba as nb,collections; from pinreach import load
TH=dict(poly=.18,li=.1,m1=.36,m2=.36,m3=.845,m4=.845); LIM=dict(poly=50,li=75,m1=400,m2=400,m3=400,m4=400); U=200.
@nb.njit(cache=True)
def link(x1,y1,x2,y2,lo,hi,p,bs,NX,NY,head,nxt,idx,k):      # union of all pairs of touching shapes that share a conductor; lo..hi: bit mask of the conductors
    def f(a):
        while p[a]!=a: p[a]=p[p[a]]; a=p[a]
        return a
    for i in range(len(x1)):
        for a in range(x1[i]//bs,x2[i]//bs+1):
            for b in range(y1[i]//bs,y2[i]//bs+1):
                j=head[a*NY+b]
                while j>=0:
                    q=idx[j]
                    if (lo[i]&lo[q]) and x1[i]<=x2[q] and x2[i]>=x1[q] and y1[i]<=y2[q] and y2[i]>=y1[q]:
                        r,s=f(i),f(q)
                        if r!=s: p[r]=s
                    j=nxt[j]
                idx[k]=i; nxt[k]=head[a*NY+b]; head[a*NY+b]=k; k+=1
    return k
BIT=dict(poly=1,li=2,m1=4,m2=8,m3=16,m4=32)
def cls(ly):      # layer of the drawing -> conductors it belongs to, is it a gate, is it diffusion
    b=ly[2:] if ly.startswith('mv') else ly
    if b in('nfet','pfet','nfetlvt','pfetlvt','pfethvt','nfethvt','nnfet','nmos','pmos','pmoshvt','pmoslvt','nmoslvt','nnmos','nmoshvt','nsonos'): return 1,1,0
    if b=='poly': return 1,0,0
    if b in('polycont','xpolycontact'): return 3,0,0
    if b in('ndiffc','pdiffc','psubdiffcont','nsubdiffcont'): return 2,0,1
    return {'locali':2,'viali':6,'metal1':4,'via1':12,'metal2':8,'via2':24,'metal3':16,'via3':48,'metal4':32}.get(b,0),0,0
def perim(z):      # true outline length of overlapping rectangles, um
    X,Y=np.unique(z[:,[0,2]]),np.unique(z[:,[1,3]]); m=np.zeros((len(X)+1,len(Y)+1),np.int8)
    for a,b,c,d in z: m[np.searchsorted(X,a)+1:np.searchsorted(X,c)+1,np.searchsorted(Y,b)+1:np.searchsorted(Y,d)+1]=1
    dx,dy=np.diff(X),np.diff(Y); return ((abs(np.diff(m,axis=0))[:,1:-0 or None][:,:len(dy)]*dy).sum()+(abs(np.diff(m,axis=1))[1:,:][:len(dx)]*dx[:,None]).sum())/U
LB=[]; FLAG=[]
def run(L,show=40):      # L: list of (layer, rectangles)
    R=[];K=[];G=[];Df=[];N=[]; un=set()
    for ly,z in L:
        c,gt,df=cls(ly)
        if not c: un.add(ly); continue
        z=np.asarray(z,np.int64).reshape(-1,4); R.append(z); K+=[c]*len(z); G+=[gt]*len(z); Df+=[df]*len(z); N+=[ly]*len(z)
    R=np.concatenate(R); global OFF; OFF=(R[:,0].min(),R[:,1].min()); R-=np.array(list(OFF)*2); K=np.array(K,np.int64); G=np.array(G,bool); Df=np.array(Df,bool); N=np.array(N); w,h=(R[:,2]-R[:,0])/U,(R[:,3]-R[:,1])/U; ar=w*h; pe=2*(w+h); bs=2000; NX,NY=int(R[:,2].max()//bs+2),int(R[:,3].max()//bs+2)
    nb_=int((((R[:,2]//bs)-(R[:,0]//bs)+1)*((R[:,3]//bs)-(R[:,1]//bs)+1)).sum()); print(len(R),'shapes; layers left out:',sorted(un)); bad=0
    for s,ly in enumerate(('poly','li','m1','m2','m3','m4')):
        m=(2<<s)-1; q=np.flatnonzero(K&m); k=K[q]&m; r=R[q]; p=np.arange(len(q)); link(r[:,0],r[:,1],r[:,2],r[:,3],k,k,p,bs,NX,NY,np.full(NX*NY,-1),np.empty(nb_,np.int64),np.empty(nb_,np.int64),0)
        while True:
            t=p[p]
            if (t==p).all(): break
            p=t
        n=len(q); ga=np.bincount(p,ar[q]*G[q],n); di=np.bincount(p,Df[q]*1.,n); nm={'poly':'poly','li':'locali'}.get(ly,'metal'+ly[1]); mt=np.bincount(p,pe[q]*(N[q]==nm)*TH[ly],n); j=np.flatnonzero((ga>0)&(di==0)); ra=mt[j]/ga[j]; nn={}
        if s==0:      # finished nets, only to name the pieces
            fp=np.arange(len(R)); link(R[:,0],R[:,1],R[:,2],R[:,3],K,K,fp,bs,NX,NY,np.full(NX*NY,-1),np.empty(nb_,np.int64),np.empty(nb_,np.int64),0)
            while (fp[fp]!=fp).any(): fp=fp[fp]
        for i in np.flatnonzero(ra>LIM[ly]):      # exact value, and the names on this piece
            t=np.flatnonzero(p==j[i]); FLAG.append((ly,r[t][N[q][t]=='metal2']+np.array(list(OFF)*2))); z=r[t][N[q][t]==nm]; ra[i]=perim(z)*TH[ly]/ga[j[i]]; e=R[(fp==fp[q[t[0]]])&((K&28)>0)]; nn[i]=(sorted({a for a,x,y in LB if ((e[:,0]<=x-OFF[0])&(e[:,2]>=x-OFF[0])&(e[:,1]<=y-OFF[1])&(e[:,3]>=y-OFF[1])).any()})[:4],[int(v/U) for v in r[t[0]][:2]])
        o=np.argsort(-ra); v=int((ra>LIM[ly]).sum()); bad+=v
        print(f'{ly}: {len(j)} pieces with a gate and no diffusion, largest ratio {ra[o[0]] if len(o) else 0:.0f}, limit {LIM[ly]}, above it {v}',[(round(float(ra[i])),'gate %.2f um2'%ga[j[i]],nn.get(i)) for i in o[:show] if ra[i]>LIM[ly]],flush=True)
    return bad
if __name__=='__main__':
    n=sys.argv[1]
    if n=='test': L=[('nmos',[(0,0,30,84)]),('poly',[(0,84,30,176)]),('polycont',[(0,126,30,160)]),('locali',[(-20,110,50,176)]),('viali',[(0,126,30,160)]),('metal1',[(-20,110,200000,176)])]; print('must fail in m1:',run(L)); print('must pass (diffusion on the net):',run(L+[('ndiffc',[(0,150,30,170)])])); raise SystemExit
    L=[]; R,_,_=load(n); L+=[(a,z) for a,z in R.items() if z]
    try: P=json.load(open(n+'_nets.json'))['place']
    except KeyError: P={}
    for c,dx,dy in (P.values() if isinstance(next(iter(P.values()),None),list) and isinstance(next(iter(P.values()))[0],str) else []):
        Q,lb,_=load(c); d=np.array([round(dx*U),round(dy*U)]*2); LB+=[(c+'.'+l[5],(l[1]+l[3])/2+d[0],(l[2]+l[4])/2+d[1]) for l in lb]; L+=[(a,np.array(z)+d) for a,z in Q.items() if z]
    v=run(L); print('violations:',v)
    if 'fix' not in sys.argv: raise SystemExit
    # tie-down: a small n+ diffusion under a metal 2 wire of the piece, at a free place next to a substrate contact, written into the drawing of the block
    low=np.concatenate([z for a,z in L if a in('poly','polycont','locali','viali','metal1','nwell','dnwell','uhrpoly','xpolycontact') or 'diff' in a or 'fet' in a]); tapc=np.concatenate([z for a,z in L if a=='psubdiffcont']); new=collections.defaultdict(list)
    for ly,m2 in FLAG:
        if ly=='m4': continue      # trim pins: the pad has its own diodes
        best=None
        for a,b,c,d in m2:
            if d-b!=64: continue      # a plain track
            y=(b+d)//2; xs=np.arange(a+40,c-40,20)
            if not len(xs): continue
            n_=low[(low[:,1]<y+125)&(low[:,3]>y-125)]; ok=np.array([not ((n_[:,0]<x+245)&(n_[:,2]>x-125)).any() for x in xs]); xs=xs[ok]
            for x in xs:
                e=np.hypot(np.maximum(0,np.maximum(tapc[:,0]-x,x-tapc[:,2])),np.maximum(0,np.maximum(tapc[:,1]-y,y-tapc[:,3]))).min()
                if best is None or e<best[0]: best=(e,x,y)
        assert best,('no place',ly); e,x,y=best; k=next(k for k,(c,dx,dy) in P.items() for Q in [load(c)[0]] for z in [[v for q in Q.values() for v in q]] if min(v[0] for v in z)+dx*U<=x<=max(v[2] for v in z)+dx*U and min(v[1] for v in z)+dy*U<=y<=max(v[3] for v in z)+dy*U); c,dx,dy=P[k]; new[c].append((round(x-dx*U),round(y-dy*U))); low=np.concatenate([low,[[x-60,y-62,x+180,y+62]]]); print('tie-down in',c,'at %.1f %.1f um'%((x-dx*U)/U,(y-dy*U)/U),'substrate contact at %.1f um'%(e/U))
    for c,q in new.items():
        if 'dry' in sys.argv: continue
        t=open(c+'.mag').read(); i=t.index('<< labels >>'); o=''
        for ly,w,h,v in(('ndiff',50,50,0),('ndiffc',17,17,0),('locali',20,40,0),('viali',17,17,0),('metal1',34,50,0),('via1',26,26,0),('psubdiff',29,62,140),('psubdiffcont',17,38,140),('locali',17,54,140)): o+=f'<< {ly} >>\n'+''.join(f'rect {x+v-w} {y-h} {x+v+w} {y+h}\n' for x,y in q)      # the substrate contact beside it keeps the latch-up distance
        open(c+'.mag','w').write(t[:i]+o+t[i:])
