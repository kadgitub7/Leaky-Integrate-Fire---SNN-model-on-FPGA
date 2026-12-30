#!/bin/bash
# antenna rules (charge collected by long metal on gates during manufacture) of a checked block, inside WSL after check.sh. usage: antenna.sh dir name
N=$2; P=$HOME/pdk/sky130/sky130B/libs.tech; cd $HOME/lay/$N || exit 1; export PDK_ROOT=$HOME/pdk/sky130 PDK=sky130B PDKPATH=$HOME/pdk/sky130/sky130B
cat > ant.tcl <<X
load $N
select top cell
extract do local
extract no all
extract all
antennacheck debug
antennacheck run
puts "ANTENNA-DONE"
quit -noprompt
X
$HOME/tools/inst/bin/magic -dnull -noconsole -rcfile $P/magic/sky130B.magicrc ant.tcl > ant.log 2>&1; cp ant.log $1/antenna_$N.txt; grep -ciE "violation" ant.log; tail -3 ant.log
