#!/bin/bash
# the complete final netlist (v11) in the slow and the fast corner, one V beat each (record 228, 1424 s), from before FIRE to 7 ms after go; pass A then pass B (monocor.py)
export V10=1 TRIG=first NETL=spice/ecg_system_v11.spice WTS=weights_v2 PYTHONIOENCODING=utf8 TR=5 AT=1e-13 CTF=1e-15 RTF=3e-4 SN=.285
python -u -W ignore monocor.py ss 228 1423.668 .433 > results/trig/monocor_ss.log 2>&1 &
sleep 240
python -u -W ignore monocor.py ff 228 1423.668 .433 > results/trig/monocor_ff.log 2>&1 &
wait; echo MONOCOR-DONE
