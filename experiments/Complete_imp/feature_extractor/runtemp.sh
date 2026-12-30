#!/bin/bash
# temperature with the trim of 37 C: fast silicon at 45 C, slow silicon at 20 C. Settled state, the nine windows of the typical corner, then the transistor classifier at the same temperature. Finished runs are kept.
export V10=1 TRIG=first MAXSTEP=.03 TR=5 CT=1e-15 AT=1e-13 RT=1e-4
( TEMPC=45 python -u -W ignore corner.py prep ff > log10/prep_ff_t45.txt 2>&1 & TEMPC=20 python -u -W ignore corner.py prep ss > log10/prep_ss_t20.txt 2>&1 & wait )
one(){ export TEMPC=$1; t=$(printf %.0f $4); f=log10/cor_$2_t$1_$3_$t.txt; [ -e $f ] || python -u -W ignore corner.py run $2 $3 $4 $5 > $f 2>&1; }; export -f one
grep -hE "^tt " v10_list.txt | sort -u | while read c k t T; do echo 45 ff $k $t $T; echo 20 ss $k $t $T; done | xargs -P 4 -L1 bash -c 'one $0 $1 $2 $3 $4'
unset MAXSTEP TR CT AT RT; export WTS=weights_v2
( TEMPC=45 FE=_v10_t45 TAG=_v10_t45 python -W ignore clscor.py ff > log10/clscor_ff_t45.txt 2>&1 & TEMPC=20 FE=_v10_t20 TAG=_v10_t20 python -W ignore clscor.py ss > log10/clscor_ss_t20.txt 2>&1 & wait )
