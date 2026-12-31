"""diagnosis after the INCART test, nothing is changed because of it: size of the QRS in the detector's lead, triggers per record"""
import numpy as np,wfdb; D='C:/Users/kadhi/ecg_data/'; z=np.load('results/incart_incart.npz'); P=np.r_[z['I'].argmax(1),np.full(len(z['M']),9)]; Y=np.r_[z['y'],z['M']]; R=np.r_[z['rec'],z['Mrec']]; u=np.unique(z['rec']); O=[]
from scipy.signal import butter,sosfiltfilt
so=butter(2,[1,40],btype='band',fs=1440,output='sos')
for n,r in enumerate(u):
    q=np.load(f'{D}work_incart/{r}.npz'); s=sosfiltfilt(so,q['s'].astype(float),axis=0); b=(q['r']*4)[5:-5]; w=np.stack([np.ptp(s[i-86:i+87],axis=0) for i in b]); m=R==r; O.append((r-9000,100*(P[m]==Y[m]).mean(),(P[m]==9).sum(),m.sum(),*np.median(w,0),z['false'][n]))
O=np.array(O); np.savetxt('results/incart_records.txt',O,fmt='%.3f',header='record accuracy missed beats QRS_II_mV QRS_V1_mV false_triggers')
print('median QRS peak to peak, all records: II %.2f mV, V1 %.2f mV'%tuple(np.median(O[:,4:6],0))); print('records with more than 5 %% missed:'); [print('  I%02d acc %.1f missed %d of %d, II %.2f mV, V1 %.2f mV, false %d'%tuple(x)) for x in O[O[:,2]>.05*O[:,3]]]
print('smallest QRS in II:'); [print('  I%02d acc %.1f missed %d of %d, II %.2f mV, V1 %.2f mV, false %d'%tuple(x)) for x in O[np.argsort(O[:,4])[:9]]]
k=~np.isin(R-9000,[3,4,5]); print('beats outside I03 to I05: %d, accuracy %.2f, missed %.2f %%'%(k.sum(),100*(P[k]==Y[k]).mean(),100*(P[k]==9).mean()))
i=[f'I{int(x):02d}' for x in O[O[:,2]>.05*O[:,3]][:,0]]; print(i)
