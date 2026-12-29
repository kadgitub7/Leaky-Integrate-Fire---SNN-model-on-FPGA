# Engineering reference of the analog ECG classifier

State: 28 December 2026. Simulation results only, no silicon.

| File | Content |
|---|---|
| `A_Master_Engineering_Reference` (.pdf, .docx) | everything: theory, circuits, training, verification, failures, literature, open work, appendices |
| `B_System_Architecture` | short architecture reference |
| `C_Circuit_and_Netlist`, `C_netlist_inventory.xlsx` | every circuit; the spreadsheet has every device |
| `D_Verification_and_Results` | tests, conditions, results, limits |
| `E_Paper_Guide` | plan for the paper, literature, reviewer questions, references |
| `F_Discrepancies_and_Open_Issues` | contradictions between old and new statements, missing evidence |
| `Source_of_Truth.xlsx` | subsystems, configuration, results, discrepancies, open issues |
| `src/`, `src_b/`, `data/`, `figures/`, `tools/` | sources; change these, not the PDFs |
| `source_documents/` | the original task description and the old paper draft |

Rebuild (Windows with Word, Python with python-docx, PyMuPDF, Pillow): `bash tools/make_all.sh`, about two minutes. Text for results that are still running is in `data/fill.json`.
