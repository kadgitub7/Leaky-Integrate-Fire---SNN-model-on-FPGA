#!/bin/bash
# the four complete-netlist beats with the final netlist of 29 December (new detector and amplifiers, retrained weights). Complete simulation from 15 ms before FIRE to 7 ms after go. Each run waits until fewer than 7 simulators are busy.
export V10=1 TRIG=first NETL=spice/ecg_system_v10.spice WTS=weights_v2 TAG=_v10 SNAP=_v10 STANDBY=results/standby_v10.ic
python -u -W ignore mono.py standby > results/trig/mono_standby_v10.log 2>&1 || exit 1
slot(){ while [ "$(powershell -NoProfile -Command '(Get-Process ngspice_con -ErrorAction SilentlyContinue | Measure-Object).Count' | tr -d '\r')" -ge 7 ]; do sleep 30; done; }
run(){ slot; SN=$2 python -u -W ignore mono.py $3 $4 $5 > results/trig/mono_$1_v10.log 2>&1 & sleep 60; }
run N .345 221 624.0603 .492
run V .285 228 1423.668 .432
run S .386 232 144.7751 .533
run F .312 213 1428.856 .465
wait; echo done > results/trig/mono_v10.done
