"""quick connectivity check of the assembled core without Magic: which metal group does every block pin belong to? usage: flatcheck.py core10"""
import sys,json,collections; from pinreach import load; n=sys.argv[1]; q=json.load(open(n+'_nets.json')); OUT=collections.defaultdict(list); labs=[]; ly=None; T=[]
for l in open(n+'.mag'):
    w=l.split()
    if w[:1]==['<<']: ly=w[1]
    elif w[:1]==['rect'] and ly!='labels': OUT[ly].append(tuple(map(int,w[1:5])))
    elif w[:1]==['use']: T.append([w[1],w[2]])
    elif w[:1]==['transform']: T[-1]+=[int(w[3]),int(w[6])]
top=[(l,z) for l,v in OUT.items() for z in v]
for c,k,dx,dy in T:
    R,lab,_=load(c); np_=len(json.load(open(c+'_nets.json'))['pins'])
    for l in ('metal1','metal2','metal3','metal4','via1','via2','via3'): OUT[l]+=[(a+dx,b+dy,x+dx,y+dy) for a,b,x,y in R.get(l,[])]
    labs+=[(l[0],(l[1]+l[3])//2+dx,(l[2]+l[4])//2+dy,f'{k}.{l[5]}') for l in lab[:np_]]
f=open('_flat.mag','w'); f.write('magic\n'); [f.write(f'<< {l} >>\n'+''.join('rect %d %d %d %d\n'%z for z in v)) for l,v in OUT.items()]; f.write('<< labels >>\n'+''.join(f'rlabel {a} {x} {y} {x} {y} 0 {s}\n' for a,x,y,s in labs)); f.close()
