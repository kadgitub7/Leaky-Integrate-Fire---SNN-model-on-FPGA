#!/bin/bash
# classifier on transistors with the new sequencer (netlist v11), go from its real driver through the drawn wire (0.62 pF): the held features of the front-end corner runs, all corners and the two temperature cases; control: old sequencer in the slow corner. Two at a time.
export WTS=weights_v2 GODRV=.62 PYTHONIOENCODING=utf8
j(){ echo "$1 TEMPC=$2 FE=$3 TAG=$4 GOWIN=$5 SEQ_OLD=$6"; }
{ j ss 37 _v10 _v11 8 0; j tt 37 _v10 _v11 5 0; j fs 37 _v10 _v11 5 0; j ss 20 _v10_t20 _v11_t20 14 0; j ff 37 _v10 _v11 5 0; j sf 37 _v10 _v11 7 0; j ff 45 _v10_t45 _v11_t45 5 0; j ss 37 _v10 _v11old 8 1; } | xargs -P 2 -L 1 bash -c 'co=$0; env "$@" bash -c "python -W ignore clscor.py $co > log10/clsgo_$co\$TAG.txt 2>&1"'
echo CLSGO-DONE
