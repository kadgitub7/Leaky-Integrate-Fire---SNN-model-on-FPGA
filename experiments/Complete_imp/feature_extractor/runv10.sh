#!/bin/bash
# the corner windows of 27 December repeated with the blocks of 29 December (detector v10, amplifier loads, sampling switches). DS2 windows: a check, nothing is tuned with them. usage: runv10.sh list parallel      list lines: corner record t0 T
export V10=1 TRIG=first MAXSTEP=.03 TR=5 CT=1e-15 AT=1e-13 RT=1e-4
one(){ t=$(printf %.0f $3); until [ -e results/corner_$1_v10.npz ]; do sleep 10; done; [ -s results/cor_$2_${t}_$1_v10.npz ] || python -u -W ignore corner.py run $1 $2 $3 $4 > log10/cor_$1_$2_$t.txt 2>&1; }; export -f one
xargs -a $1 -P ${2:-3} -L1 bash -c 'one $0 $1 $2 $3'
