"""fixed gain loss of the features by the wiring of the drawn extractor (../layout, coup.py) with the frozen weights, on DS1 only; and the same with the loss taken back by the classifier's input gain (resistor r1/ra of each feature)"""
from train import *; from clsys import iface
z=np.load(f'{R_}/weights.npz'); c,h=iface(); n=Chip(0); n.w1.data=torch.tensor(z['w1']); n.w2.data=torch.tensor(z['w2']); X,y,r=feat(g.DS1)
W=dict(shielded=[216,141,234,209,0,172,144,0],unshielded=[186,98,213,197,0,136,103,0]); C=np.array([2000,1000,1000,2000,1e9,1000,1000,1e9])      # fF, order f0..f7
a=lambda G,q=0.: stats(predict(n,prep(X*G+q,c,h)),y)[[0,1,2,3]].round(2)
print('order: accuracy, recall N, S, V (%)'); print('as designed',a(1.),flush=True)
for k,w in W.items(): G=1/(1+np.array(w)/C); print(k,'gains',G.round(3),a(G),flush=True)
