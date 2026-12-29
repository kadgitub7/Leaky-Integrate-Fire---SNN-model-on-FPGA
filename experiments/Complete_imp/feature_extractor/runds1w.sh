# retrained weights on transistors: 48 DS1 beats (class answers) and the 16 calibration beats with inner nodes; two at a time beside the complete-circuit runs
export TRIG=first WTS=weights_v2
python -W ignore scorev2.py DS1 > results/scorev2_DS1.txt 2>&1 && python smpv2.py DS1 && ls results/smp_DS1w.npz results/smp_DS1c2.npz || exit 1
( bash runcls_all.sh DS1w 1 ) &
( for a in 0 4 8 12; do python -u -W ignore probecls.py DS1c2 $a $((a+4)); done > results/trig/probe_DS1c2.log 2>&1 ) &
wait; echo done > results/trig/ds1w.done
