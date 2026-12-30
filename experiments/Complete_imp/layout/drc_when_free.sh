#!/bin/bash
# run check.sh for blocks one after another in one WSL session, as soon as enough memory is free (WSL does not start when memory is short). usage: [MINMB=2300] drc_when_free.sh block ...
cd "$(dirname "$0")"; W=$(tr -d '\r\n' < .wslpath)
for i in $(seq 1 300); do f=$(powershell -c "[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1KB)" | tr -d '\r')
  if [ "$f" -gt ${MINMB:-2300} ]; then MSYS_NO_PATHCONV=1 timeout 1800 wsl -d Ubuntu -- bash "$W/checkall.sh" "$W" "$@" 2>&1 | tr -d '\0' | tail -3 | tee .wslout; grep -q WSL-DONE .wslout && break; fi; sleep 60; done
for b in "$@"; do echo "== $b"; grep -E "^DRC|log:|Number|rror" chk_$b.txt | cut -c1-200; done
