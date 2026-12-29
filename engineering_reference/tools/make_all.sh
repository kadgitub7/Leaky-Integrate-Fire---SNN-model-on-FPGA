#!/bin/bash
# all deliverables: Word files at the same time, then PDFs one after the other in one Word instance. run in engineering_reference/
export PYTHONUTF8=1; python tools/fill.py; bash tools/make_a.sh > build/log_master.txt 2>&1 &
sleep 4; for k in "B X" C D E F; do python tools/make_rest.py $k > "build/log_rest_${k:0:1}.txt" 2>&1 & done; wait
grep -hi "error\|^eq \|missing fig\|table columns\|open place" build/log_*.txt; python tools/build.py pdf ?_*.docx
