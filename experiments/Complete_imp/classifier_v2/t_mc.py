"""Monte Carlo on the behavioural twin: accuracy against each non-ideality, on a DS1 subset (DS2 is not touched here).
sigmas in mV: neuron input offset, row driver, conditioning amplifier (referred to the feature through GAIN), layer-2 sink; WTA+mirror in relative current"""
import sys; from net import *; from data import load
def load_net(f='results/weights.npz'):
    n=Chip(0); z=np.load(f); n.w1.data=torch.tensor(z['w1']); n.w2.data=torch.tensor(z['w2']); return n
if __name__=='__main__':
    torch.set_num_threads(2); X,y,_,_,_,_=load(); j=np.random.default_rng(0).permutation(len(X))[:4000]; X,y=X[j],y[j]; n=load_net(); Z={k:0. for k in BASE}
    print('clean',np.round(stats(predict(n,X),y),1))
    for nm,p in [(k,{**Z,k:v}) for k,v in BASE.items()]+[('all',BASE)]:
        a=mc(n,X,y,p,N=12); print(f'{nm:18s} mean',np.round(np.nanmean(a,0),1),'worst chip acc %.1f'%a[:,0].min(),flush=True)
