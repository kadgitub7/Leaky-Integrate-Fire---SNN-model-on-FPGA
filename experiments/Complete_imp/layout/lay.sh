#!/bin/bash
# draw + check blocks in parallel. usage: lay.sh "name width [par]" ...
W=$(tr -d '\r\n' < .wslpath)
for a in "$@"; do case "$a" in xbar*) python genarr.py ${a#xbar} ;; *) python genlay.py $a ;; esac || exit 1; done
for a in "$@"; do b=${a%% *}; case "$a" in *as=*) b=${a##*as=};; esac; (MSYS_NO_PATHCONV=1 wsl -d Ubuntu -- bash "$W/check.sh" $b "$W" 2>&1 | tr -d '\0' > chk_$b.txt) & done; wait
for a in "$@"; do b=${a%% *}; case "$a" in *as=*) b=${a##*as=};; esac; echo "== $b"; grep -E "^DRC|log:|Number|rror" chk_$b.txt; done
