#!/bin/bash
# deliverable A: fill tables, build Word and PDF. run in engineering_reference/
export PYTHONUTF8=1; python tools/fill.py; python tools/build.py A_Master_Engineering_Reference.docx "Analog ECG Classification System" "Master Engineering Reference and Verification Dossier|State of the work: 31 December 2026. Simulation results only; no silicon." build/0*.md build/10_appendices.md
