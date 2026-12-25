#!/bin/bash
# transistor classifier on every front-end run, final weights
ls results/e2e_*_tt.npz | sed 's#results/##; s#.npz##' | xargs -P ${1:-4} -I{} sh -c 'python -W ignore e2e.py class {} tt > results/cls_{}.txt 2>&1'
echo done > results/cls.done
