#!/bin/bash
# second worker for v10_list.txt, from the end of the list; skips windows that another worker has begun. usage: runv10b.sh list parallel
export V10=1 TRIG=first MAXSTEP=.03 TR=5 CT=1e-15 AT=1e-13 RT=1e-4
one(){ t=$(printf %.0f $3); f=log10/cor_$1_$2_$t.txt; [ -e $f ] || python -u -W ignore corner.py run $1 $2 $3 $4 > $f 2>&1; }; export -f one
tac $1 | xargs -P ${2:-2} -L1 bash -c 'one $0 $1 $2 $3'
