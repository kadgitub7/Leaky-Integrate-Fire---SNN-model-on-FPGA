"""the complete system of 29 December: spice/ecg_system*.spice with the v10 detector and amplifiers (low-threshold loads) and the low-threshold sampling switches. usage: export_v10.py source target"""
import os,sys,re,collections; a=sys.argv[1:]; sys.argv=['x']; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','..','rpeak_detector_v10'))
import build10; os.environ['V10']='1'; import corner
t=open(a[0]).read(); n=corner.sw10(build10.patch(t)); n=n.replace('* R-peak detector (rpeak_detector_v9, detector team, unchanged)','* R-peak detector v10 (rpeak_detector_v9 with low-threshold loads, see experiments/rpeak_detector_v10)')
def uniqnames(n):      # some capacitors have the name of a resistor or block beside them (seq: XE, XD1..3; classifier: Xvcm). Harmless in ngspice (inner nodes have different paths), but other tools refuse it: the second one gets XC or XR in front
    o,seen,k=[],set(),0
    for l in n.split('\n'):
        w=l.split(None,1)
        if l.startswith('.subckt'): seen=set()
        elif w and w[0][:1] in 'Xx':
            if w[0].lower() in seen: q='C' if 'cap_mim' in l else 'R' if 'res_' in l else None; assert q,l; l='X'+q+w[0][1:]+' '+w[1]; assert l.split()[0].lower() not in seen; k+=1
            seen.add(l.split()[0].lower())
        o.append(l)
    print('renamed parts:',k); return '\n'.join(o)
n=uniqnames(n)
d=[x for x,b in collections.Counter(re.findall(r'(?m)^\.subckt (\S+)',n)).items() if b>1]; assert not d,d; used={x for l in re.sub(r'\n\+',' ',n).split('\n') if l[:1]=='X' for x in [re.sub(r'\s\w+=(\{[^}]*\}|\S+)','',l).split()[-1]]}; have=set(re.findall(r'(?m)^\.subckt (\S+)',n)); print('undefined:',sorted(x for x in used-have if not x.startswith('sky130'))); assert 'rpeak_detector_v9' not in used
open(a[1],'w').write(n); print(a[1],len(n.split('\n')),'lines',collections.Counter(re.findall(r'sky130_fd_pr__\w+',n)).most_common(8))
