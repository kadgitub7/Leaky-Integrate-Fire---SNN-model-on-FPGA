"""summary of results/chipscal_<corner>.txt and mean class errors"""
import re,os,numpy as np
for c in('ss','tt','ff'):
    f=f'results/chipscal_{c}.txt'
    if not os.path.exists(f): continue
    D={'as made':[],'calibrated':[]}
    for l in open(f):
        m=re.match(r'\w\w \d+ (calibrated)? ?accuracy.*?\[([^\]]*)\] precision',l)
        if m: D[m[1] or 'as made'].append([float(v) for v in m[2].split()])
    for k,v in D.items():
        if v: v=np.array(v); print(c,k,len(v),'chips, mean accuracy, recall N S V F',v.mean(0).round(2),'worst %.2f, below 94: %d'%(v[:,0].min(),(v[:,0]<94).sum()))
