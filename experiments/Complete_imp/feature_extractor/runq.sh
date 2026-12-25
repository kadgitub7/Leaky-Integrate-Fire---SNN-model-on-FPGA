#!/bin/bash
# feature extractor alone: corners, supply, temperature and mismatch, three at a time
run(){ n=$1; shift; python -W ignore t_fx.py "$@" > results/fxq_$n.txt 2>&1; }
( run ss 208 1070.3 .97 ss; run sf 208 1070.3 .97 sf; run t20 208 1070.3 .97 tt temp=20; run mc2 208 1070.3 .48 tt mc=2; run mc5 208 1070.3 .48 tt mc=5 ) &
( run ff 208 1070.3 .97 ff; run fs 208 1070.3 .97 fs; run t45 208 1070.3 .97 tt temp=45; run mc3 208 1070.3 .48 tt mc=3; run mc6 208 1070.3 .48 tt mc=6 ) &
( run tt 208 1070.3 .97 tt; run vlo 208 1070.3 .97 tt vdd=.81; run vhi 208 1070.3 .97 tt vdd=.99; run mc4 208 1070.3 .48 tt mc=4; run mc7 208 1070.3 .48 tt mc=7 ) &
wait; echo done > results/runq.done
