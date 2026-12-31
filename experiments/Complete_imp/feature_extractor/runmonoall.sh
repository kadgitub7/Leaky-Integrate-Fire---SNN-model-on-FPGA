#!/bin/bash
# all six complete beats of the final netlist v12 (no bypass): V in the slow and fast corner, V F N S typical. A run starts when fewer than 8 simulators are busy.
export V10=1 TRIG=first NETL=spice/ecg_system_v12.spice WTS=weights_v2 PYTHONIOENCODING=utf8
slot(){ while [ "$(powershell -NoProfile -Command '(Get-Process ngspice_con -ErrorAction SilentlyContinue | Measure-Object).Count' | tr -d '\r')" -ge 8 ]; do sleep 30; done; }
run(){ slot; SN=$3 python -u -W ignore monocor.py $2 $4 $5 $6 > results/trig/monoall_$2_$1.log 2>&1 & sleep 45; }
run V ff .285 228 1423.668 .433
run V ss .285 228 1423.668 .433
run V tt .285 228 1423.668 .432
run F tt .312 213 1428.856 .465
run N tt .345 221 624.0603 .492
run S tt .386 232 144.7751 .533
wait; echo MONOALL-DONE
