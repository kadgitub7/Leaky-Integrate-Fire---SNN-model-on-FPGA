#!/bin/bash
# mismatch and corner at the same time: complete front end, the same four chips (seeds 1 to 4) as in the typical corner, in the slow and the fast corner; one beat of record 221. Then the classifier with its own mismatch is covered by the ten-chip model. Waits until fewer than 7 simulators are busy.
export V10=1 TRIG=first MAXSTEP=.03 TR=5 CT=1e-15 AT=1e-13 RT=1e-4 PYTHONIOENCODING=utf8
slot(){ while [ "$(powershell -NoProfile -Command '(Get-Process ngspice_con -ErrorAction SilentlyContinue | Measure-Object).Count' | tr -d '\r')" -ge 7 ]; do sleep 60; done; }
one(){ export MM=$2; python -u -W ignore corner.py prep $1 > log10/mm_prep_$1_$2.txt 2>&1; python -u -W ignore corner.py run $1 221 541.7806 .51 > log10/mm_run_$1_$2.txt 2>&1; }
for j in "ss 1" "ff 1" "ss 2" "ff 2" "ss 3" "ff 3" "ss 4" "ff 4"; do slot; one $j & sleep 100; done; wait; echo MMCOR-DONE
