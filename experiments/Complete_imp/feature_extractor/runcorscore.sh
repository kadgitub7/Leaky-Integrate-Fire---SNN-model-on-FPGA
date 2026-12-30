#!/bin/bash
# DS2 in the corners with the final blocks: detector v10 in the slow corner as gate signal x 0.95 and +0.5 mV (measured mean 0.98), and pessimistic x 0.90 and +1 mV
until [ -s results/trig/cormodel_ff_v10.txt ]; do sleep 10; done
python -W ignore t_latetrig.py slow10=0.5:0.95 slow10p=1.0:0.90 > results/latetrig_v10.txt 2>&1
for c in ss ff; do CO=$c FE=_v10 SETS_="$([ $c = ss ] && echo slow10 slow10p)" python -W ignore corscore.py > results/corscore_${c}_v10.txt 2>&1; done; cat results/latetrig_v10.txt results/corscore_*_v10.txt | cut -c1-400
