"""which way out has every pin of a block? The metal 3 line under the pin label is extended to the upper or lower edge of the block; reports the first obstacle. usage: pinreach.py block ..."""
import re,sys,collections
def load(n):
    R=collections.defaultdict(list); lab=[]; ly=None; sc=1.
    for l in open(n+'.mag'):
        w=l.split()
        if w[:1]==['magscale']: sc=int(w[1])/int(w[2])
        elif w[:1]==['<<']: ly=w[1]
        elif w[:1]==['rect'] and ly not in('labels','checkpaint'): R[ly].append(tuple(map(int,w[1:5])))
        elif w[:1]==['rlabel']: a=w[1:]; lab.append((a[0],*map(int,a[1:5]),a[-1]))
        elif w[:1]==['flabel']: a=w[1:]; lab.append((a[0],*map(int,a[1:5]),a[-1]))
    return R,lab,sc
if __name__=='__main__':
    for n in sys.argv[1:]:
        R,lab,sc=load(n); xs=[v for q in R.values() for z in q for v in(z[0],z[2])]; ys=[v for q in R.values() for z in q for v in(z[1],z[3])]; bb=(min(xs),min(ys),max(xs),max(ys)); print(n,'scale',sc,'box',bb,'layers',{k:len(v) for k,v in R.items() if 'metal' in k or 'via' in k or 'mim' in k},'labels',len(lab))
        for l in lab[:32]: print('  ',l)
