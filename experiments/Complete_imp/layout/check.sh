#!/bin/bash
# design rules (full Magic deck), extraction and LVS of one block, run inside WSL. usage: check.sh name [dir]
N=$1; H=${2:-$(pwd)}; P=$HOME/pdk/sky130/sky130B/libs.tech; W=$HOME/lay/$N; rm -rf $W; mkdir -p $W; cp $H/$N.mag $H/${N}_sch.spice $W; for u in $(awk '$1=="use"{print $2}' $H/$N.mag | sort -u); do cp $H/$u.mag $W; done; cd $W; export PDK_ROOT=$HOME/pdk/sky130 PDK=sky130B PDKPATH=$HOME/pdk/sky130/sky130B
cat > run.tcl <<X
load $N
select top cell
drc euclidean on
drc style drc(full)
drc check
drc catchup
set n [drc list count total]
puts "DRC-ERRORS \$n"
foreach {why boxes} [drc listall why] { puts "DRC [llength \$boxes] x \$why at [lindex \$boxes 0]" }
extract all
ext2spice lvs
ext2spice -o ${N}_lvs.spice
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice -o ${N}_pex.spice
gds write $N.gds
quit -noprompt
X
$HOME/tools/inst/bin/magic -dnull -noconsole -rcfile $P/magic/sky130B.magicrc run.tcl > magic.log 2>&1; grep -E "^DRC" magic.log | head -${LINES_:-25}; grep -iE "error|warn" magic.log | grep -v "^DRC" | sort | uniq -c | head -8
netgen-lvs -batch lvs "${N}_lvs.spice $N" "${N}_sch.spice $N" $P/netgen/sky130B_setup.tcl lvs.txt > lvs.log 2>&1; grep -E "Final result|Circuits match|Netlists do not match|Property errors|property errors|Top level cell failed|Number of (devices|nets)|Cell pin lists|mismatch" lvs.txt lvs.log | sort -u | head -14; cp ${N}_pex.spice $N.gds $H/ 2>/dev/null; cp lvs.txt $H/${N}_lvs.txt
