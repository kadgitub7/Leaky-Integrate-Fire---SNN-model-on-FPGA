"""the classifier with its programming circuit attached, in normal use (PROG=0, VPP=VWL=VDD, pads at ground), against the classifier without it: same DS1 beats, retrained weights.
patch(): isolation switch inside the loop of every row amplifier and neuron, bus switches (off) on every row and column, clamps (off) on the amplifier inputs, gate lines through their drivers.
usage: cls_prog.py tag(base|prog) first last"""
import os,sys; H_=os.path.dirname(os.path.abspath(__file__)); A=sys.argv[1:]; os.environ['WTS']='weights_v2'; sys.path.insert(0,H_); import ckt; from ckt import *; sys.path.insert(0,os.path.join(H_,'..','feature_extractor')); sys.argv=['x']
import re
def patch(n,co='tt'):
    from sp import lib
    def sw(name,f):
        nonlocal n; q=re.search(r'(?ms)^\.subckt %s .*?^\.ends[^\n]*'%name,n); n=n[:q.start()]+f(q[0])+n[q.end():]
    off=lambda t,x:[m('o1'+t,'0','0',x,'0',NH,20,.5),m('o2'+t,'0','vdda',x,'vdda',PV,40,.5)]
    row=lambda x:'\n'.join(nat('I','drv','vdda',x,4)+off('s',x)+[m('o3',x,'0','0','0',NH,10,.5),m('o4','0','vdda',x,'vdda',PV,20,.5)])
    def amp(t,inp):
        L=[]
        for l in t.split('\n'):
            w=l.split()
            if w[0] in('XP','XN'): w[1]='drv'
            if w[0]=='XC': w[2]='drv'
            L.append(' '.join(w))
        L[0]+=' vdda'; return '\n'.join(L[:-1]+[row('out'),m('oc',inp,'0','0','0',NH,2 if inp=='inp' else 10,.5)]+(off('c',inp) if inp=='col' else [])+[L[-1]])
    sw('rowdrv',lambda t:amp(t,'inp')); sw('neuron',lambda t:amp(t,'col')); n=re.sub(r'(?m)^(X\S+ .* vdd) (rowdrv|neuron)$',r'\1 vdda \2',n)
    def snk(t): L=t.split('\n'); L[0]+=' vdda'; return '\n'.join(L[:-1]+off('c','col')+[m('oc','col','0','0','0',NH,10,.5),L[-1]])
    sw('sink',snk); n=re.sub(r'(?m)^(X\S+ .* vdd) sink$',r'\1 vdda sink',n)
    # gate lines: one per column, driven from VWL (= vdda) by the column driver's inverter with its input at 0
    n=re.sub(r'(?m)^(Xc(?:rn|rp)\d+_(\d+) \S+ \S+) vdda cell',r'\1 wa\2 cell',n); n=re.sub(r'(?m)^(Xd\d+_(\d) \S+ \S+) vdda cell',r'\1 wb\2 cell',n)
    W='\n'.join(x for q,k in (('wa',64),('wb',5)) for i in range(k) for x in inv(f'w{q}{i}','0',f'{q}{i}',1.5,3,'vdda')+[f'Cw{q}{i} {q}{i} 0 {60 if q=="wa" else 130}f'])
    n=n.replace('\nXseq go en',f'\n{W}\nXseq go en',1); L=lib(co); assert L in n; return n.replace(L,L+'\n'+INC(co),1)
if __name__=='__main__':
    tag,a,b=A[0],int(A[1]),int(A[2]); os.chdir(os.path.join(H_,'..','feature_extractor')); import clsfast as F,numpy as np,time
    if tag=='prog': old=F.net; F.net=lambda co='tt',**k:patch(old(co,**k),co)
    z=np.load('results/smp_DS1.npz'); lab=z['lab']; ix=np.concatenate([np.flatnonzero(lab==c)[:3] for c in range(4)])[a:b]; w=time.time(); I,y,E,ts,X,ys=F.batch(f'cprog_{tag}_{a}',z['V'][ix],timeout=3000); dec=[int(np.argmax(q)) if (q>.9).sum()==1 else -1 for q in y]
    np.savez(f'{H_}/results/cls_{tag}_{a}.npz',I=I,E=E,ts=ts,dec=dec,lab=lab[ix],ix=ix); print(tag,'decisions',dec,'labels',lab[ix].tolist(),'nJ',E.round(2).tolist(),'us',ts.round(2).tolist(),f'{time.time()-w:.0f} s\n',(I*1e6).round(3).tolist(),flush=True)
