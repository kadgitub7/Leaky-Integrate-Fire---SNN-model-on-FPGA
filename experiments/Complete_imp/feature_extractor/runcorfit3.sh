# corner refit with the consistent sample, and a sweep of the P-wave memory level in the slow corner
export TRIG=first WTS=weights_v2
p(){ CO=$1 python -u -W ignore probecls.py $2 $3 $(($3+$4)) >> results/trig/probe_$2.log 2>&1; }
rm -f results/probe_DS1c_ss_*.npz results/probe_DS1c_ff_*.npz; for c in ss ff; do echo "consistent sample, fine steps" > results/trig/probe_DS1c_$c.log; done
( p ss ssb5 0 4; p ss ssb5 4 4; p ff DS1c_ff 0 4 ) & ( p ss DS1c_ss 0 4; p ss DS1c_ss 4 4; p ff DS1c_ff 4 4 ) & ( p ss DS1c_ss 8 4; p ss DS1c_ss 12 4; p ff DS1c_ff 8 4; p ff DS1c_ff 12 4 ) & wait
for c in ss ff; do CO=$c SET=DS1c_$c python -W ignore fitcls.py > results/refit_fit_$c.txt 2>&1; CO=$c python -W ignore corscore.py > results/corscore_$c.txt 2>&1; done
