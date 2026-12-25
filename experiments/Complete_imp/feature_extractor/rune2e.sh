#!/bin/bash
# all listed beats through the transistor front end, five at a time, then each through the transistor classifier
one(){ python -W ignore e2e.py front $1 $2 $3 tt > results/e2e_$1_$2.log 2>&1; t=e2e_$1_$(printf %.0f $2)_tt; [ -f results/$t.npz ] && python -W ignore e2e.py class $t tt >> results/e2e_$1_$2.log 2>&1; }
export -f one
tr -d '\r' < ${1:-results/e2e_list.txt} | xargs -P ${2:-5} -L1 bash -c 'one $0 $1 $2'
echo done > results/e2e.done
