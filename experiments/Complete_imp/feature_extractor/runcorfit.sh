# refit of the classifier model in the slow and fast corner (open issue O25); one simulator per corner
export TRIG=first WTS=weights_v2
one(){ export CO=$1; python -W ignore cellcurve.py > results/trig/cellcurve_$1.txt 2>&1; for a in 0 4 8 12; do python -u -W ignore probecls.py DS1c_$1 $a $((a+4)); done > results/trig/probe_DS1c_$1.log 2>&1; SET=DS1c_$1 python -W ignore fitcls.py > results/refit_fit_$1.txt 2>&1; }
one ss & one ff & wait; echo done > results/trig/corfit.done
