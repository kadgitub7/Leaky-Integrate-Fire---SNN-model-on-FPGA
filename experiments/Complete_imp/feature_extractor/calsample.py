"""DS1 beats for calibrating the classifier model: chosen only by their feature voltages (annotation not looked at) so that every channel is covered from its lowest to its highest values, extremes included. The 48 beats of smp_DS1 stay out and are the check. usage: calsample.py -> results/smp_DS1c.npz"""
import sys; sys.argv=['x']
from train import *; from clsys import iface
z=np.load(f'{R_}/all_DS1.npz'); c,h=iface(); H=z['V'][:,:8]-z['V'][:,8:9]; u=(H-c)/h; lo,hi=np.percentile(u,[.2,99.8],axis=0); K=9; B=np.clip(((u-lo)/(hi-lo)*K).astype(int),0,K-1); ok=((u>=lo-.3)&(u<=hi+.3)).all(1); ok[np.load(f'{R_}/smp_DS1.npz')['id']]=False; ok&=z['y']>=0; J=np.where(ok)[0]; C=np.zeros((8,K)); pick=[]
r=np.random.default_rng(20261228)
for _ in range(16):
    s=sum(1/(1+C[i][B[J,i]])**2*(C[i][B[J,i]]<3) for i in range(8)); s=s+r.random(len(J))*1e-3; j=J[np.argmax(s)]; pick.append(j)
    for i in range(8): C[i,B[j,i]]+=1
i=np.array(pick); np.savez(f'{R_}/smp_DS1c.npz',V=z['V'][i],lab=z['y'][i],id=i,w=np.ones(16)); print('levels hit per channel (of %d):'%K,(C>0).sum(1),'\nrange, units of half range: lowest',u[i].min(0).round(2),'highest',u[i].max(0).round(2),'\nDS1 0.2 % and 99.8 %',lo.round(2),hi.round(2),'\nclasses',np.bincount(z['y'][i]),'records',len(set(z['rec'][i])))
