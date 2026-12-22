"""Does a realistic front-end (AC coupling + finite output swing) or a swapped lead change the result? All beats, 360 Hz grid."""
import json; from batch import *; from scipy.signal import butter,sosfilt
P=json.load(open(os.path.join(HERE,'design_params.json'))); UP=1; D=with_ref(load_all(UP),UP); ex=ThreadPoolExecutor(2)
def run_(f,lab):
    def j(d):
        x=d['x'][prim(d)].astype(float); q=dict(d); y=f(x).astype(np.float32); q['x']=np.stack([y,y]); return runK(q,[P]*K,UP)[0]
    t=np.sum(list(ex.map(j,D)),0); print('%-44s Se %.2f PPV %.2f  mean err %.2f ms'%(lab,*summary(*t[:3]),t[5]/t[0]),flush=True)
hp=lambda f:(lambda x:sosfilt(butter(1,f,'high',fs=360,output='sos'),x-x[0]))
run_(lambda x:x,'ideal AFE'); run_(hp(.5),'0.5 Hz AC coupling')
for L in (400,300,200): run_(lambda x:np.clip(hp(.5)(x),-L/100,L/100),'0.5 Hz AC coupling, output clips at +-%d mV'%L)
d=[q for q in D if q['rec']==114][0]; y=d['x'][0]; print('record 114 on V5 instead of MLII:',runK({**d,'leads':np.array(['MLII','V5'])},[P]*K,UP)[0][:3])
