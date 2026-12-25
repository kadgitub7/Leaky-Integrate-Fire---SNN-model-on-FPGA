"""spread of the extractor over mismatch chips and corners, same beat: features against the nominal chip, mV"""
import glob; from cmpfx import *
def one(tag):
    t,C,r=load(tag); E=lambda n:t[1:][(C[n][1:]>.45)&(C[n][:-1]<=.45)&(t[1:]>.05)]; go=E('go'); at=lambda n,x:np.interp(x,t,C[n]); g_=go[0]
    X=np.array([at(f'f{i}',g_+2e-6)-at('vcm',g_) for i in range(8)])*1e3; e=lambda x:(at('e0',x)-at('vcm',x))*1e3; bd,a,b,c=(E(n)[0] for n in ('bd','q14','q69','q83'))
    # error of the switched capacitors alone: feature against the difference it should be, from this chip's own waveforms
    Y=np.array([(at('rr',E('pr')[0])-at('em',r[0]-1e-3))*1e3,(at('e1',bd+1e-4)-at('m1',r[0]-1e-3))*1e3,(at('rr',E('pr')[0])-at('rr',r[0]-1e-3))*1e3,np.nan,e(c),(at('e0',bd)-at('m0',r[0]-1e-3))*1e3,e(b)-e(a),e(bd)])
    return X,X-Y,np.array([a,b,c])-r[0],-np.trapezoid(C['i'],t)/t[-1]*1e9,at('vcm',g_),len(go)
if __name__=='__main__':
    n=one('fx_208_tt_nom'); print('nominal',n[0].round(1),'own error',n[1].round(1),'delays ms',(n[2]*1e3).round(1),'nA',n[3].round(2)); M=[]
    for f in sorted(glob.glob(f'{RUN}/fx_208_*.npz')):
        tag=os.path.basename(f)[:-4]
        if tag=='fx_208_tt_nom' or os.path.getmtime(f)<os.path.getmtime('results/frozen.sha'): continue
        q=one(tag); print(tag[7:],'- nominal',(q[0]-n[0]).round(1),'| own error',(q[1]-n[1]).round(1),'| delays x',(q[2]/n[2]).round(3),'nA',q[3].round(2),'vcm',q[4].round(4),'go',q[5]); 
        if '_chip' in tag: M.append((q[0]-n[0],q[2]/n[2],q[3],q[1]-n[1]))
    if M: print('mismatch 1 sigma: features mV',dict(zip(NM,np.std([a[0] for a in M],0,ddof=1).round(1))),'| own error mV',np.std([a[3] for a in M],0,ddof=1).round(1),'| delays',np.std([a[1] for a in M],0,ddof=1).round(3),'| supply nA',np.mean([a[2] for a in M]).round(2),len(M),'chips')
