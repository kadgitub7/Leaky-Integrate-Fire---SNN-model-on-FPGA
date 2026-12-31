"""the connected core of the chip: all eight drawn blocks and the bias diodes placed and wired. Blocks stay cells; the wires run on metal 3 and 4, found by a maze router on a 1 um grid that sees every shape of the blocks. Sensitive lines are routed first and keep extra distance.
Not in it: pads and their protection, programming circuit.
usage: assemble_core.py  -> <NAME>.mag, <NAME>_sch.spice, <NAME>_nets.json"""
import sys,re,json,collections,time,numpy as np,numba as nb; from pinreach import load
H=__import__('os').path.dirname(__import__('os').path.abspath(__file__)); U=200; NAME='core15'
# block, instance, lower left corner of its box, um
GAP=60.; FXY=1431.+GAP
PLACE=dict(cls=('cls15',0,0),fx=('fxcore12',0,FXY),det=('rpeak_detector_v10',508,FXY),fe9=('fe9_10',508,FXY+733+22),fe2=('fe2_10',508+328+16,FXY+733+22),conv=('c_halver',770,0),iref=('iref10',770,1240),bias=('bias9',770,1060),vbd=('vbdio',1025,1068))
SIG={'f%d'%i:[('fx',f'f{i}'),('cls',f'f{i}')] for i in range(8)}
SIG.update(vcm=[('fx','vcm'),('cls','vref')],ecg1=[('fe9','ecg'),('fx','ecg0'),('det','ecg')],ecg2=[('fe2','out'),('fx','ecg1')],d_vref=[('bias','vref'),('det','vref')],d_vg=[('bias','vg'),('det','vg')],vb=[('iref','out'),('vbd','vb'),('bias','vb'),('conv','vb'),('det','vb'),('fe9','vb'),('fe2','vb'),('fx','vb')],
 trig=[('det','fire'),('fx','trig')],rs1=[('fe9','rs'),('det','clr')],go=[('fx','go'),('cls','go')],en=[('fx','en'),('cls','en')],
 in1p=[('fe9','inp')],in1n=[('fe9','inn')],in2p=[('fe2','inp')],in2n=[('fe2','inn')],**{f'y{i}':[('cls',f'y{i}')] for i in range(5)},**{f'b{i}':[('iref',f'b{i}')] for i in range(4)},**{f'dt{i}':[('fx',f'dt{i}')] for i in range(4)},
 v09=[('conv','out'),('iref','vdd'),('bias','vdd'),('det','vdd'),('fx','vdd'),('fe9','vdd'),('fe2','vdd'),('cls','vdd09')],vss=[(b,'vss') for b in('cls','conv','iref','bias','vbd','det','fx','fe9','fe2')],vdda=[('cls','vdda'),('conv','vin'),('conv','vc')])
CRIT=['f%d'%i for i in range(8)]+['vcm','ecg1','ecg2','d_vref','d_vg','vb','in1p','in1n','in2p','in2n']; W={'v09':1.2,'vss':3.2,'vdda':3.2}; ORDER=['f%d'%i for i in range(8)]+['vcm','in1p','in1n','in2p','in2n','ecg1','ecg2','vdda','vss','d_vref','d_vg','go','en','trig','rs1','y0','y1','y2','y3','y4','v09','vb','b0','b1','b2','b3','dt0','dt1','dt2','dt3']
EDGE={}      # port -> edge of the core
EDGE.update({a:'T' for a in('in1p','in1n','in2p','in2n')},**{f'y{i}':'L' for i in range(5)},**{f'b{i}':'R' for i in range(4)},**{f'dt{i}':'L' for i in range(4)},vdda='R',vss='R',v09='R')
def comp(R,lab,pin,np_):      # shapes of metal 1 to 3 that hang together with the pin label
    y,a,b,c,d,_=next(l for l in lab[:np_] if l[5]==pin); ML=('metal1','metal2','metal3'); A={k:np.array(R[k]) for k in ML}; T={'via1':np.array(R['via1']),'via2':np.array(R['via2'])}; NB=dict(metal1=[('via1','metal2')],metal2=[('via1','metal1'),('via2','metal3')],metal3=[('via2','metal2')])
    hit=lambda Z,q:np.flatnonzero((Z[:,0]<=q[2])&(Z[:,2]>=q[0])&(Z[:,1]<=q[3])&(Z[:,3]>=q[1])); seen=set(); st=[(y,i) for i in hit(A[y],(a,b,c,d))]
    while st:
        k=st.pop()
        if k in seen: continue
        seen.add(k); ly,i=k; q=A[ly][i]; st+=[(ly,j) for j in hit(A[ly],q)]
        for v,o in NB[ly]:
            for t in hit(T[v],q): st+=[(o,j) for j in hit(A[o],T[v][t])]
    o={ly:[tuple(A[ly][i]/U) for l,i in seen if l==ly] for ly in ML}; o['via']=[tuple(z/U) for z in T['via2'] if any((z[0]<=q[2]*U)&(z[2]>=q[0]*U)&(z[1]<=q[3]*U)&(z[3]>=q[1]*U) for q in o['metal2'])]; return o
@nb.njit(cache=True)
def route(blk,cost,src,dst,NX,NY,via):      # Dijkstra with bucket queue (small integer costs); node = l*NX*NY + x*NY + y
    N=2*NX*NY; D=np.full(N,1<<30,np.int32); P=np.full(N,-1,np.int32); K=128; B=[[0] for _ in range(K)]
    for k in range(K): B[k].pop()
    n=0
    for s in src: D[s]=0; B[0].append(s); n+=1
    c=0
    while n>0:
        q=B[c%K]
        while len(q)>0:
            u=q.pop(); n-=1
            if D[u]!=c: continue
            if dst[u]:
                o=[u]
                while P[u]>=0: u=P[u]; o.append(u)
                return o,c
            l=u//(NX*NY); r=u-l*NX*NY; x=r//NY; y=r-x*NY
            for k in range(5):
                a,b,m=x,y,l; e=0
                if k==0: a+=1
                elif k==1: a-=1
                elif k==2: b+=1
                elif k==3: b-=1
                else: m=1-l; e=via
                if a<0 or b<0 or a>=NX or b>=NY: continue
                v=m*NX*NY+a*NY+b
                if blk[v]&1 or (k==4 and (blk[v]&2 or blk[u]&2)): continue
                d=c+e+(0 if k==4 else cost[v]*(1 if (k<2)==(m==1) else 2))      # metal 4 prefers east-west, metal 3 north-south
                if d<D[v]: D[v]=d; P[v]=u; B[d%K].append(v); n+=1
        c+=1
    return [-1],-1
def main():
    w0=time.time(); BL={}; own={}
    for k,(n,x,y) in PLACE.items():
        R,lab,_=load(f'{H}/{n}'); xs=[v for ly,q in R.items() if ly!='checkpaint' for z in q for v in(z[0],z[2])]; ys=[v for q in R.values() for z in q for v in(z[1],z[3])]; bb=(min(xs),min(ys),max(xs),max(ys)); dx,dy=round(x*U)-bb[0],round(y*U)-bb[1]; dx,dy=dx//10*10,dy//10*10; BL[k]=dict(n=n,R=R,lab=lab,dx=dx,dy=dy,bb=bb,np_=json.load(open(f'{H}/{n}_nets.json'))['pins'])
    X1=max(b['dx']+b['bb'][2] for b in BL.values())/U; Y1=max(b['dy']+b['bb'][3] for b in BL.values())/U; OX=OY=12; NX,NY=int(X1)+2*OX,int(Y1)+2*OY; print('core',round(X1),'x',round(Y1),'um; grid',NX,NY,flush=True)
    ob=[[],[]]
    for k,b in BL.items():
        d=np.array([b['dx'],b['dy'],b['dx'],b['dy']])
        for ly,l in(('metal3',0),('metal4',1),('mimcap',1)):
            if b['R'].get(ly): ob[l].append((np.array(b['R'][ly])+d)/U)
    ob=[np.concatenate(q) for q in ob]; pin={}; caps=np.concatenate([(np.array(b['R']['mimcap'])+np.array([b['dx'],b['dy']]*2))/U for b in BL.values() if b['R'].get('mimcap')])
    for a,q in SIG.items():
        for k,p in q:
            b=BL[k]; c=comp(b['R'],b['lab'],p,len(b['np_'])); s=np.array([b['dx'],b['dy'],b['dx'],b['dy']])/U; pin[a,k,p]={ly:[tuple(np.array(z)+s) for z in v] for ly,v in c.items()}
    over=np.zeros((NX,NY),bool)
    for b in BL.values(): x1,y1,x2,y2=[(v+d)/U for v,d in zip(b['bb'],(b['dx'],b['dy'])*2)]; over[int(x1+OX):int(x2+OX)+1,int(y1+OY):int(y2+OY)+1]=1
    def mark(rects,r,m=None):
        m=np.zeros((NX,NY),bool) if m is None else m
        for x1,y1,x2,y2 in rects:
            q=r+(.1 if min(x2-x1,y2-y1)>2.9 else 0.); a,b,c,d=int(np.ceil(x1-q+OX-1e-6)),int(np.ceil(y1-q+OY-1e-6)),int(np.floor(x2+q+OX+1e-6)),int(np.floor(y2+q+OY+1e-6)); m[max(a,0):c+1,max(b,0):d+1]=1
        return m
    wires={0:[],1:[]}; out=collections.defaultdict(list); info={}; lab=[]; S3=BL
    def add(ly,x1,y1,x2,y2): out[ly].append((min(x1,x2),min(y1,y2),max(x1,x2),max(y1,y2)))
    for a in ORDER:
        hw=W.get(a,.4)/2; t0=time.time(); mine={0:[],1:[]}; ownsh=[z for (n,k,p),c in pin.items() if n==a for z in c['metal3']]; os_=set(ownsh)
        fo=[[tuple(z) for z in ob[0] if tuple(z) not in os_],[tuple(z) for z in ob[1]]]
        key={(round(z[0],3),round(z[1],3),round(z[2],3),round(z[3],3)) for z in ownsh}; fo[0]=[z for z in fo[0] if (round(z[0],3),round(z[1],3),round(z[2],3),round(z[3],3)) not in key]
        cl=.34 if hw<1.5 else .44; vr=max(hw,.25); M=[]
        for l in(0,1):
            ew=[(x1-e,y1-e,x2+e,y2+e) for (x1,y1,x2,y2),n in wires[l] for e in[(.4 if n in CRIT and a in CRIT else .8 if n in CRIT or a in CRIT else 0.)]]
            m1=mark(ew,hw+cl,mark(fo[l],hw+cl)); m2=mark(ew,vr+cl,mark(fo[l],vr+cl)); m1,m2=(mark(caps,hw+1.37,m1),mark(caps,vr+1.37,m2)) if l==0 else (m1,m2); M.append((m1,m2))
        near=mark(ownsh,hw+cl); bk=np.concatenate([(m1*1+m2*2).astype(np.uint8).ravel() for m1,m2 in M]); co=np.where(over,3,1).astype(np.int32); c0=co.copy(); c0[near]=6; cost=np.concatenate([c0.ravel(),co.ravel()])
        def starts(c):      # grid points on or beside metal 3 of the pin, else places for a via on its metal 2
            S={}
            for x1,y1,x2,y2 in c['metal3']:
                if x2-x1>30 and y2-y1>30: continue
                for x in range(int(np.ceil(x1-.5+OX)),int(np.floor(x2+.5+OX))+1):
                    for y in range(int(np.ceil(y1+.3+OY)),int(np.floor(y2-.3+OY))+1):
                        if 0<=x<NX and 0<=y<NY and not bk[x*NY+y]&1: S[x*NY+y]=('m3',x1,y1,x2,y2)
            for x1,y1,x2,y2 in c['metal2']:
                if y2-y1>.5: continue
                ym=(y1+y2)/2
                for x in range(int(np.ceil(x1+.2+OX)),int(np.floor(x2-.2+OX))+1):
                    y=round(ym+OY); u=x*NY+y
                    if any(abs(x-OX-(v[0]+v[2])/2)<.6 and abs(ym-(v[1]+v[3])/2)<.6 for v in c['via']): continue      # not beside a via of the block
                    if u not in S and not bk[u]&3: S[u]=('m2',x-OX,ym)
            if not S:      # a net without a track of its own: a pad right on its short piece of metal 2
                for x1,y1,x2,y2 in c['metal2']:
                    xm,ym=(x1+x2)/2,(y1+y2)/2; x,y=round(xm+OX),round(ym+OY); S.update({x*NY+y:('m2',xm,ym)} if not bk[x*NY+y]&1 else {})
            return S
        todo=[starts(pin[a,k,p]) for k,p in SIG[a]]; names=[f'{k}.{p}' for k,p in SIG[a]]
        if a in EDGE:
            e=EDGE[a]; r=[x*NY+NY-3 for x in range(3,NX-3)] if e=='T' else [2*NY+y for y in range(3,NY-3)] if e=='L' else [(NX-3)*NY+y for y in range(3,NY-3)]; todo.append({u:('edge',) for u in r if not bk[u]&1}); names.append('edge')
        for (k,p),s,n in zip(SIG[a],todo,names): assert s,(a,n,'no way in',pin[a,k,p])
        tree=dict(todo[0]); left=list(range(1,len(todo))); L=0
        while left:
            dst=np.zeros(2*NX*NY,np.uint8)
            for i in left: dst[list(todo[i])]=1
            p,c=route(bk,cost,np.array(sorted(tree),np.int64),dst,NX,NY,10); assert c>=0,(a,'no path to',[names[i] for i in left])
            i=next(i for i in left if p[0] in todo[i]); left.remove(i); q=[(u//(NX*NY),(u%(NX*NY))//NY,(u%(NX*NY))%NY) for u in p]
            for u,s in((p[0],todo[i].get(p[0])),(p[-1],tree.get(p[-1]))):
                if s and s[0]=='m3': x,y=q[0 if u==p[0] else -1][1:]; X_,Y_=x-OX,y-OY; mine[0].append((min(X_-hw,s[3]-.1),Y_-hw,max(X_+hw,s[1]+.1),Y_+hw))
                if s and s[0]=='m2': x,y=q[0 if u==p[0] else -1][1:]; out['via2'].append((s[1]-.14,s[2]-.14,s[1]+.14,s[2]+.14)); mine[0].append((min(s[1],x-OX)-.25,min(s[2],y-OY)-.25,max(s[1],x-OX)+.25,max(s[2],y-OY)+.25))
                if s and s[0]=='edge': lab.append(('metal3',q[0 if u==p[0] else -1][1]-OX,q[0 if u==p[0] else -1][2]-OY,a))
            # wires: straight pieces; beside the pin's own metal the slit is filled
            j=0
            while j<len(q)-1:
                l,x,y=q[j]; k=j+1
                if q[k][0]!=l:
                    for m in(0,1): mine[m].append((x-OX-vr,y-OY-vr,x-OX+vr,y-OY+vr))
                    nv=max(1,int((2*vr-.2)/.8)); g=[(z-(nv-1)/2)*.8 for z in range(nv)]
                    for gx in g:
                        for gy in g: out['via3'].append((x-OX+gx-.2,y-OY+gy-.2,x-OX+gx+.2,y-OY+gy+.2))
                    j=k; continue
                dx,dy=q[k][1]-x,q[k][2]-y
                while k+1<len(q) and q[k+1][0]==l and (q[k+1][1]-q[k][1],q[k+1][2]-q[k][2])==(dx,dy): k+=1
                x2,y2=q[k][1:]; mine[l].append((min(x,x2)-OX-hw,min(y,y2)-OY-hw,max(x,x2)-OX+hw,max(y,y2)-OY+hw)); L+=abs(x2-x)+abs(y2-y); j=k
            for l,x,y in q:
                if l==0:
                    X_,Y_=x-OX,y-OY
                    for x1,y1,x2,y2 in ownsh:      # a wire that ends just above or below the end of the pin's metal: close the slit too
                        if x2-x1<8 and X_+hw>x1-.35 and X_-hw<x2+.35:
                            if y2<Y_+hw and Y_-hw<y2+.35 and Y_>y2-.01: mine[0].append((min(x1,X_-hw),max(y2-.9,y1),max(x2,X_+hw),Y_+hw))
                            if y1>Y_-hw and Y_+hw>y1-.35 and Y_<y1+.01: mine[0].append((min(x1,X_-hw),Y_-hw,max(x2,X_+hw),min(y1+.9,y2)))
                    for x1,y1,x2,y2 in ownsh:
                        if x1-.52-hw-cl<=X_<=x2+.52+hw+cl and y1<=Y_<=y2 and x2-x1<8 and y2-y1>2 and (X_-hw>x2-.01 or X_+hw<x1+.01 or x1-hw<X_<x2+hw) and min(abs(X_-hw-x2),abs(x1-X_-hw),0 if x1-hw<=X_<=x2+hw else 9)<.45: mine[0].append((min(x1,X_-hw),max(y1,Y_-hw),max(x2,X_+hw),min(y2,Y_+hw)))
            for u in p: tree.setdefault(int(u),('t',))
            tree.update({u:s for u,s in todo[i].items() if u not in tree and s[0]!='edge'})      # of the edge only the point that was reached
        for l in(0,1):      # slits below the smallest spacing between two shapes of the same net are filled
            for _ in range(2):
                Z=mine[l]+(ownsh if l==0 else []); Z_=np.array(Z); new=[]
                for z in mine[l]:
                    for j in np.flatnonzero((Z_[:,0]<z[2]+.31)&(Z_[:,2]>z[0]-.31)&(Z_[:,1]<z[3]+.31)&(Z_[:,3]>z[1]-.31)):
                        q=Z[j]; gx=(min(z[2],q[2]),max(z[0],q[0])); gy=(min(z[3],q[3]),max(z[1],q[1])); ox,oy=gx[0]-gx[1],gy[0]-gy[1]
                        if -.305<ox<-1e-6 and oy>0: new.append((gx[0]-.02,gy[1],gx[1]+.02,gy[0]))
                        elif -.305<oy<-1e-6 and ox>0: new.append((gx[1],gy[0]-.02,gx[0],gy[1]+.02))
                mine[l]+=new
                if not new: break
        for l in(0,1):
            for z in mine[l]: wires[l].append((z,a)); out[('metal3','metal4')[l]].append(z)
        for z in list(mine[0])[:1]: lab.append(('metal3',(z[0]+z[2])/2,(z[1]+z[3])/2,a)) if a not in EDGE else None
        info[a]=dict(length=L,shapes=len(mine[0])+len(mine[1])); print(f'{a}: {L} um, {time.time()-t0:.1f} s',flush=True)
    ports=list(EDGE); o=['magic','tech sky130B','magscale 1 2','timestamp 0']; r5=lambda v:round(v*U/5)*5 if False else round(v*U)
    for ly,q in out.items(): o+=[f'<< {ly} >>']+['rect %d %d %d %d'%tuple(r5(v) for v in z) for z in q]
    for k,b in BL.items(): o+=[f'use {b["n"]}  {k}','timestamp 0',f'transform 1 0 {b["dx"]} 0 1 {b["dy"]}','box %d %d %d %d'%b['bb']]
    P_={a:next(l for l in lab if l[3]==a) for a in ports}; o+=['<< labels >>']
    for i,a in enumerate(ports,1): ly,x,y,_=P_[a]; o+=[f'rlabel {ly} {r5(x)-4} {r5(y)-4} {r5(x)+4} {r5(y)+4} 0 {a}',f'port {i} nsew']
    o+=[f'rlabel {ly} {r5(x)-4} {r5(y)-4} {r5(x)+4} {r5(y)+4} 0 {a}' for ly,x,y,a in lab if a not in ports]+['<< end >>','']; open(f'{H}/{NAME}.mag','w').write('\n'.join(o))
    sch=[]; con={(k,p):a for a,q in SIG.items() for k,p in q}
    for n in dict.fromkeys(b['n'] for b in BL.values()): t=open(f'{H}/{n}_sch.spice').read(); t=re.sub(r'(?m)^\.end\s*$','',t); t=t if '.subckt sky130_fd_pr_reram__reram_cell' not in '\n'.join(sch) else re.sub(r'(?s)\.subckt sky130_fd_pr_reram__reram_cell.*?\.ends\n','',t); sch.append(t)
    head={n:re.search(rf'(?m)^\.subckt {n} (.*)$','\n'.join(sch))[1].split() for n in {b['n'] for b in BL.values()}}; sch+=[f".subckt {NAME} {' '.join(ports)}"]+[f"X{k} {' '.join(con.get((k,p),f'nc_{k}_{p}') for p in head[b['n']])} {b['n']}" for k,b in BL.items()]+['.ends','.end','']; open(f'{H}/{NAME}_sch.spice','w').write('\n'.join(sch))
    json.dump(dict(pins=ports,w=X1,h=Y1,info=info,place={k:[b['n'],b['dx']/U,b['dy']/U] for k,b in BL.items()}),open(f'{H}/{NAME}_nets.json','w')); print(f'{NAME}: {X1:.0f} x {Y1:.0f} um = {X1*Y1*1e-6:.2f} mm2, {time.time()-w0:.0f} s')
if __name__=='__main__': main()
