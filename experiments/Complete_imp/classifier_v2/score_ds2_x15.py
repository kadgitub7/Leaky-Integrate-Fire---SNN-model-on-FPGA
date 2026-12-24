"""DS2 chip-to-chip spread with the circuit errors scaled x1.5, because transistor-level mismatch runs show larger errors than the model (mccheck.txt). Same frozen weights; an evaluation, not a choice."""
from net import *; from data import load; from t_mc import load_net; import sys
torch.set_num_threads(1); _,_,_,X,y,_=load(); k=int(sys.argv[1]); p={q:(v if q=='rr' else 1.5*v) for q,v in BASE.items()}; np.save(f'results/ds2_mc15_{k}.npy',mc(load_net(),X,y,p,N=14,seed=100+k))
