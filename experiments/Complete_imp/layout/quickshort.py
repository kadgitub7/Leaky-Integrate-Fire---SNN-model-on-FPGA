"""fast connectivity check of a .mag drawing without Magic: joins touching shapes of metal 1 to 4 through their vias and reports groups that carry two different net names, and names spread over several groups. No substitute for DRC/LVS. usage: quickshort.py name"""
import sys,re,collections; n=sys.argv[1]; L=None; R=[]; lab=[]
ORD=['locali','metal1','metal2','metal3','metal4','metal5']; V={'viali':('locali','metal1'),'mcon':('locali','metal1'),'via1':('metal1','metal2'),'m2contact':('metal1','metal2'),'via2':('metal2','metal3'),'via3':('metal3','metal4'),'via4':('metal4','metal5')}
for l in open(n+'.mag'):
    if l.startswith('<<'): L=l.split()[1]
    elif l.startswith('rect') and L in ORD+list(V): 
        q=tuple(map(int,l.split()[1:5])); [R.append((y,)+q) for y in (V[L] if L in V else (L,))]; 
        if L in V: R[-1]=R[-1]+(len(R)-2,)
    elif l.startswith('rlabel'): w=l.split(); w=[a for a in w if a!='s']; lab.append((w[1],(int(w[2])+int(w[4]))//2,(int(w[3])+int(w[5]))//2,w[-1]))
p=list(range(len(R)))
def f(a):
    while p[a]!=a: p[a]=p[p[a]]; a=p[a]
    return a
B=2000; H=collections.defaultdict(list)
for i,r in enumerate(R):
    if len(r)>5: p[f(i)]=f(r[5])
    for a in range(r[1]//B,r[3]//B+1):
        for b in range(r[2]//B,r[4]//B+1): H[r[0],a,b].append(i)
for k,q in H.items():
    q.sort(key=lambda i:R[i][1])
    for x,i in enumerate(q):
        for j in q[x+1:]:
            if R[j][1]>R[i][3]: break
            if R[j][2]<=R[i][4] and R[j][4]>=R[i][2] and f(i)!=f(j): p[f(i)]=f(j)
G=collections.defaultdict(set); N=collections.defaultdict(set); miss=0
for y,a,b,s in lab:
    c=[i for i in H[y,a//B,b//B] if R[i][1]<=a<=R[i][3] and R[i][2]<=b<=R[i][4]]
    if not c: miss+=1; continue
    G[f(c[0])].add(s); N[s].add(f(c[0]))
print(len(R),'shapes',len(lab),'labels',miss,'without metal'); sh=[sorted(q) for q in G.values() if len(q)>1]; print('groups with several names:',len(sh),[q[:12] for q in sh[:8]]); op={k:len(q) for k,q in N.items() if len(q)>1}; print('names in several groups:',len(op),dict(list(op.items())[:25]))
