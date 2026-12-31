#!/bin/bash
# the front end as drawn (fxcore12 with the delay trim pins set per corner, all blocks extracted, core wiring) in the slow and the fast corner; the same windows ran without wiring
export V10=1 TRIG=first MAXSTEP=.03 TR=5 CT=1e-15 AT=1e-13 RT=1e-4 PEX=2 TAG=_pex12 PYTHONIOENCODING=utf8
python -u -W ignore corner.py run ss 221 541.7806 .51 > log10/pex_ss_221.txt 2>&1
python -u -W ignore corner.py run ss 213 1428.856 .50 > log10/pex_ss_213.txt 2>&1
python -u -W ignore corner.py run ff 213 1428.856 .50 > log10/pex_ff_213.txt 2>&1
echo PEXCOR-DONE
