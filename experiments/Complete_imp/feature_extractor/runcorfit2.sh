# corner refit with fine time steps (runcorfit.sh used coarse ones: runs stopped, single rows wrong)
export TRIG=first WTS=weights_v2
p(){ CO=$1 python -u -W ignore probecls.py DS1c_$1 $2 $(($2+4)) >> results/trig/probe_DS1c_$1.log 2>&1; }
rm -f results/trig/corfit.done; for c in ss ff; do echo "fine steps" > results/trig/probe_DS1c_$c.log; done
( p ff 0; p ff 4; p ff 8; p ff 12 ) & ( p ss 12; p ss 4; p ss 0; p ss 8 ) & wait
for c in ss ff; do CO=$c SET=DS1c_$c python -W ignore fitcls.py > results/refit_fit_$c.txt 2>&1; done; echo done > results/trig/corfit.done
