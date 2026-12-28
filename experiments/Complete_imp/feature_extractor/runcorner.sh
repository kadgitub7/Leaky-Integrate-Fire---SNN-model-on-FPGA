#!/bin/bash
# the slow and fast corners end to end: 1. five beats in all corners (typical = control): two in a row, N V (the second one starts from what the circuit itself has stored), then S V F, 2. one random window of every DS2 record in the slow and fast corner. Finished runs are kept. usage: COS="ss ff tt" runcorner.sh parallel
COS=${COS:-ss ff tt}; export MAXSTEP=.03 TR=5 CT=${CT:-1e-15} AT=1e-13      # steps and tolerances: quiet common level, right token ring, no sticking at the detector's window edge (jit.py, t_race.py)
until [ -e results/corner_tt.npz ] && [ -e results/corner_ss.npz ] && [ -e results/corner_ff.npz ]; do sleep 10; done
one(){ t=$(printf %.0f $3); ls results/cor_$2_*_$1.npz 2>/dev/null | grep -qE "cor_$2_($t|$((t-1))|$((t+1)))_$1.npz" || python -u -W ignore corner.py run $1 $2 $3 $4 > results/trig/cor_$1_$2_$t.log 2>&1; }; export -f one
( for c in $COS; do echo $c 221 624.0603 .97; done
  for w in "232 144.7751 .56" "228 1423.668 .47" "213 1428.856 .50"; do for c in $COS; do echo $c $w; done; done
  sed 's/ *[NSVFQ]* *#.*//' results/trig/ds2_all22_list.txt | while read r t T x; do for c in ${COS/tt/}; do echo $c $r $t $T; done; done ) | xargs -P ${1:-4} -L1 bash -c 'one $0 $1 $2 $3'
echo done > "results/trig/corner_${COS// /}.done"
