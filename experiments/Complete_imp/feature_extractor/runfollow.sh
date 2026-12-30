#!/bin/bash
# runs that follow the system corner windows: front end as drawn, six chips with mismatch, start-up from 0 V in the other corners, supply resistance. usage: runfollow.sh parallel
export V10=1 TRIG=first MAXSTEP=.03 TR=5 CT=1e-15 AT=1e-13 RT=1e-4 WTS=weights_v2
job(){ case $1 in
 pex) PEX=2 TAG=_pex python -u -W ignore corner.py run tt 221 541.7806 .51 > log10/pex_tt_221.txt 2>&1;;
 pexs) PEX=2 TAG=_pex python -u -W ignore corner.py run tt 213 1428.856 .50 > log10/pex_tt_213.txt 2>&1;;
 mm*) export MM=${1#mm}; python -u -W ignore corner.py prep tt > log10/mm_prep_$MM.txt 2>&1; python -u -W ignore corner.py run tt 221 541.7806 .51 > log10/mm_run_$MM.txt 2>&1;;
 ss|ff) python -u -W ignore t_start.py $1 101 500 5 > log10/start_$1_101.txt 2>&1;;
 rails) python -u -W ignore t_rails.py 1 3 > log10/rails.txt 2>&1;;
 rsup) python -u -W ignore t_rsup.py 50 > log10/rsup_50.txt 2>&1;;
esac; }; export -f job
while pgrep -f "runv10b?.sh" >/dev/null 2>&1 || [ $(grep -l wall log10/cor_* | wc -l) -lt ${MINW:-44} ]; do sleep 30; done
printf '%s\n' pex mm1 mm2 rails rsup ss mm3 pexs mm4 ff mm5 mm6 | xargs -P $1 -L1 bash -c 'job $0'; tail -qn3 log10/pex_* log10/mm_run_* log10/rails.txt log10/rsup_50.txt log10/start_* | cut -c1-600
