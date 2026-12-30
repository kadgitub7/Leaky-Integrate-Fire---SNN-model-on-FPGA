#!/bin/bash
# cross corners sf and fs: settled state of the front end, then the nine windows of the typical corner. Finished runs are kept.
export V10=1 TRIG=first MAXSTEP=.03 TR=5 CT=1e-15 AT=1e-13 RT=1e-4
for c in sf fs; do [ -e results/corner_${c}_v10.npz ] || python -u -W ignore corner.py prep $c > log10/prep_$c.txt 2>&1 & done; wait
one(){ t=$(printf %.0f $3); f=log10/cor_$1_$2_$t.txt; [ -e $f ] || python -u -W ignore corner.py run $1 $2 $3 $4 > $f 2>&1; }; export -f one
grep -hE "^tt " v10_list*.txt | sort -u | while read c k t T; do echo sf $k $t $T; echo fs $k $t $T; done | xargs -P 4 -L1 bash -c 'one $0 $1 $2 $3'
