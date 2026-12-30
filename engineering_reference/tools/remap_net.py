"""moves every netlist line reference of the documents from one netlist version to the next: a line keeps its text, only its number changes. References whose line has no equal in the new file are listed. usage: remap_net.py old.spice new.spice [write]"""
import sys,re,glob,difflib,os
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); a,b=(open(f,encoding='utf8').read().split('\n') for f in sys.argv[1:3]); key=lambda l:' '.join(l.replace('rpeak_detector_v9','rpeak_detector_v10').split()); M={}
for q in difflib.SequenceMatcher(None,list(map(key,a)),list(map(key,b)),autojunk=False).get_matching_blocks():
    for i in range(q.size): M[q.a+i+1]=q.b+i+1
bad=[]; ends=[i for i,l in enumerate(a,1) if l.startswith('.ends')]
def one(n,f):
    n=int(n); 
    if n in M: return M[n]
    for d in range(1,40):      # nearest unchanged neighbour, listed for a look
        if n-d in M: bad.append((f,n,a[n-1][:70],M[n-d]+d)); return M[n-d]+d
    bad.append((f,n,'none',0)); return n
for f in sorted(glob.glob(f'{H}/src/*.md')+glob.glob(f'{H}/src_b/*.md')+glob.glob(f'{H}/data/*.md')+glob.glob(f'{H}/tools/make_rest.py')):
    s=open(f,encoding='utf8').read(); k=[0]
    def r(q): k[0]+=1; return q[1]+str(one(q[2],os.path.basename(f)))+(q[3]+str(one(q[4],os.path.basename(f))) if q[3] else '')
    t=re.sub(r'(NET[: ])(\d+)(?:([–-])(\d+))?',r,s)
    if k[0]: print(os.path.basename(f),k[0],'references')
    if 'write' in sys.argv: open(f,'w',encoding='utf8',newline='').write(t)
print('to look at:'); [print('  ',q) for q in bad]
