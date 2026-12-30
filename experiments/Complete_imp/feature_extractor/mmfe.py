"""own random threshold shift for every single transistor of a netlist, hierarchy and node names unchanged: every instance of a subcircuit becomes its own copy. sigma = AVT/sqrt(W L mult), AVT from classifier_v2/chip.py. usage: import mmfe; mmfe.uniq(netlist, seed)"""
import re,sys,os,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','classifier_v2'))
def uniq(n,seed,scale=1.,skip=('rpeak_detector_v10','rpeak_detector_v9','bias9')):      # the detector has its own trim and its own yield study (rpeak_detector_v10/yield10.py): kept nominal here, so that the features are judged alone
    from chip import AVT; rng=np.random.default_rng(seed); n=re.sub(r'\n\+',' ',n); S={}; top=[]; cur=None
    for l in n.split('\n'):
        w=l.split()
        if l.startswith('.subckt'): cur=w[1]; S[cur]=[l]
        elif l.startswith('.ends') and cur: S[cur].append('.ends'); cur=None
        elif cur: S[cur].append(l)
        else: top.append(l)
    new=[]; cnt=[0,0]; P=lambda w,k,d=None:next((float(x.split('=')[1].rstrip('u')) for x in w if x.startswith(k+'=')),d)
    kept=set()
    def keep(ty):      # an untouched block is copied as it is, with everything below it
        if ty in kept: return
        kept.add(ty); new.append('\n'.join(S[ty]))
        for x in S[ty][1:-1]:
            w=x.split(); q=w[next((k for k,y in enumerate(w) if '=' in y),len(w))-1] if w and w[0][0] in 'Xx' else None
            if q in S: keep(q)
    def line(l):
        w=l.split()
        if not w or w[0][0] not in 'Xx': return l
        i=next((k for k,x in enumerate(w) if '=' in x),len(w)); ty=w[i-1]
        if ty in AVT: cnt[0]+=1; return l+f" delvto={rng.normal(0,scale*AVT[ty]/np.sqrt(P(w,'w')*P(w,'l')*P(w,'mult',1.))):.6f}"
        if 'fet' in ty: raise ValueError('no AVT for '+ty)
        if ty in S and ty in skip: keep(ty); return l
        if ty in S:
            cnt[1]+=1; q=f'{ty}_mm{cnt[1]}'; b=S[ty]; h=b[0].split(); h[1]=q; body=[line(x) for x in b[1:-1]]; new.append('\n'.join([' '.join(h)]+body+['.ends'])); w[i-1]=q; return ' '.join(w)
        return l
    ctl=False; o=[]
    for l in top:
        ctl|=l.startswith('.control'); o.append(l if ctl else line(l)); ctl&=not l.startswith('.endc')
    print('mismatch: seed',seed,cnt[0],'transistors in',cnt[1],'copies',flush=True); k=next(i for i,l in enumerate(o) if l.startswith('.temp')); o.insert(k+1,'\n'.join(new)); return '\n'.join(o)
