"""do all start values of the complete bench (results/trig/dry.spice) belong to nodes of the exported netlist?"""
import re; t=open('results/trig/dry.spice').read(); S={m[1].lower():m[0] for m in re.finditer(r'(?ms)^\.subckt (\S+).*?^\.ends',t)}
def nodes(c,p,out):
    b=re.sub(r'\n\+',' ',S[c]).split('\n'); ports={q.lower() for q in b[0].split()[2:]}
    for l in b[1:]:
        if l and l[0] in 'xXrRbBvVfFcC' :
            w=[x for x in l.split() if '=' not in x and '{' not in x]; sub=w[-1].lower(); isx=l[0] in 'xX'
            out.update(p+x.lower() for x in (w[1:-1] if isx else w[1:3]) if x.lower() not in ports)
            if isx and sub in S: nodes(sub,p+w[0].lower()+'.',out)
    return out
N=nodes('ecg_system','x1.',set()); I=set(re.findall(r'v\((x1\.[^)]*)\)=',' '.join(l for l in t.split('\n') if l.startswith('.ic')))); print(len(N),'nodes,',len(I),'start values; not in the netlist:',sorted(x for x in I if x.lower() not in N)[:40]); print('without a start value (front end):',sorted(x for x in N-{i.lower() for i in I} if re.match(r'x1\.(xfx|xdet|xfe\d|d_)',x))[:40])
