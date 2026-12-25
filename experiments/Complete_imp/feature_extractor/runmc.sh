#!/bin/bash
# extractor alone, final netlist: nominal, corners with their delay trim (number of mirror legs), corner without trim, low supply, mismatch chips
one(){ n=$1; shift; TAG=_$n python -W ignore t_fx.py 208 1070.3 .48 "$@" > results/fxf_$n.txt 2>&1; }
export -f one
( echo "nom tt"; echo "ff19 ff legs=19"; echo "ss13 ss legs=13"; for i in 1 3 4 5 6 7 8 9; do echo "chip$i tt mc=$i"; done; echo "ss16 ss" ) | xargs -P ${1:-3} -L1 bash -c 'one $0 "$@"'
echo done > results/fxf.done
