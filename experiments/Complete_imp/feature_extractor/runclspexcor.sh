#!/bin/bash
export WTS=weights_v2 GODRV=.35 PYTHONIOENCODING=utf8
for p in 0 1; do GOWIN=10 python -W ignore t_clspexcor.py ss $p 2 3 > log10/clspexcor_ss_$p.txt 2>&1 & sleep 20; done; wait
for p in 0 1; do GOWIN=6 python -W ignore t_clspexcor.py ff $p 2 3 > log10/clspexcor_ff_$p.txt 2>&1 & sleep 20; done; wait; echo CLSPEXCOR-DONE
