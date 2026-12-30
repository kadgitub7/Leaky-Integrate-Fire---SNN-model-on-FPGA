#!/bin/bash
# one line per job in $1: "ver corner supply rec t0 T"; $2 at a time
cd "$(dirname "$0")"; xargs -a $1 -P ${2:-4} -L 1 bash -c 'python lead10.py "$@" > "log/lead_$(echo "$*" | tr " " _).txt" 2>&1' _
