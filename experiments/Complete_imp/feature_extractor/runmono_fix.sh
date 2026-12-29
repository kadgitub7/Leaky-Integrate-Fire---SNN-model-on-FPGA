#!/bin/bash
# the four complete-netlist beats of runmono.sh again with the corrected netlist of 28 December. Own start values (STANDBY, SNAP) and own results (_fix). Two at once while the transistor classifier beats are running, then the other two as well
export TAG=_fix SNAP=_fix STANDBY=results/standby_fix.ic
python -u -W ignore mono.py standby > results/trig/mono_standby_fix.log 2>&1 || exit 1
SN=.31  python -u -W ignore mono.py 221 624.0603  .497 > results/trig/mono_N_fix.log 2>&1 & sleep 60   # the pause keeps two runs from sharing one temporary netlist
SN=.246 python -u -W ignore mono.py 228 1423.668  .446 > results/trig/mono_V_fix.log 2>&1 &
until [ -e results/trig/cls_n.done ]; do sleep 60; done
SN=.344 python -u -W ignore mono.py 232 144.7751  .540 > results/trig/mono_S_fix.log 2>&1 & sleep 60
SN=.277 python -u -W ignore mono.py 213 1428.856  .478 > results/trig/mono_F_fix.log 2>&1 &
wait; echo done > results/trig/mono_fix.done
