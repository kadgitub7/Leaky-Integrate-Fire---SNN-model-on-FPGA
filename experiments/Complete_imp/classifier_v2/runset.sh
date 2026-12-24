#!/bin/sh
# transistor-level runs, three at a time: tag corner temp vdd beat_seed beats [mismatch_seed]
one(){ python t_full.py "$@" > results/full_$1.txt 2>&1; }
( one tt0 tt 27 1.8 0 5; one mc3 tt 27 1.8 13 4 3; one mc6 tt 27 1.8 16 4 6 ) &
( one mc1 tt 27 1.8 11 4 1; one mc4 tt 27 1.8 14 4 4; one mc7 tt 27 1.8 17 4 7 ) &
( one mc2 tt 27 1.8 12 4 2; one mc5 tt 27 1.8 15 4 5; one mc8 tt 27 1.8 18 4 8 ) &
wait
( one ss0 ss 0 1.62 2 5; one sf sf 27 1.62 4 5 ) & ( one ff50 ff 50 1.98 3 5; one fs fs 27 1.98 5 5 ) & ( one ss50 ss 50 1.62 6 5; python t_sys.py 0 2 > results/system.txt 2>&1; python t_sys.py 1 > results/system_ff.txt 2>&1 ) &
wait; echo done > results/runset.done
