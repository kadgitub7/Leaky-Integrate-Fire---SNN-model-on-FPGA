| Quantity | Value | Label | Method and sample | Source file | Limits |
| DS2 accuracy, nominal | 95.17 % | Modelled | Circuit model, 49,579 beats, frozen weights | RES/ds2_full_report.txt | Typical corner; model |
| Interval over patients | 91.1 to 97.9 % | Estimated | Bootstrap of 22 records | same | 22 patients |
| Recall N / S / V / F, old model | 98.91 / 36.37 / 86.80 / 18.81 % | Modelled | same beats | same | same |
| Recall N / S / V / F, refitted model | 98.18 / 51.69 / 88.24 / 17.53 % (accuracy 95.17 %) | Modelled | same beats and weights | RES/refit_DS2.txt | S gain mostly record 232 |
| Refitted model against transistors | 284 of 286 same class (old model 249) | Measured | DS2 beats not used for the fit | RES/refit_check.txt | Typical corner |
| Accuracy with transistor classifier | 95.26 % (94.90 to 95.62) | Estimated | 286 random beats, weighted | RES/ds2_transistor_sample.txt | Front end from the model |
| Same, corrected netlist | 95.17 % (94.67 to 95.67) | Estimated | the same 286 beats | RES/ds2_transistor_sample_fix.txt | Front end from the model |
| S recall on transistors, corrected netlist | 52.9 % (45.4 to 61.5) | Estimated | triggered beats; 48 close S beats; model 36.7 % | RES/ds2_transistor_class_fix.txt | Small sample |
| Agreement, ordinary beats | 176 of 176 | Measured | Transistor classifier | same | Typical corner |
| Agreement, close decisions | 88 of 110; corrected netlist 73 of 110 | Measured | Transistor classifier | same | Typical corner |
| Agreement, front end and classifier | 47 of 47 | Measured | DS2 beats, all 22 records | same | Partly chosen beats |
| Ten simulated chips, refitted model | 93.93 % mean, 92.98 % worst | Modelled | 10 × 49,579 beats | RES/ds2_chips_refit.txt | Assumed distributions |
| Retrained weights, DS2 nominal | 95.14 %; recall N/S/V/F 98.97 / 33.97 / 86.87 / 18.56 % | Modelled | 49,579 beats, scored once | RES/scorev2_DS2.txt | Typical corner; model |
| Retrained weights, transistor classifier | 95.19 % (95.00 to 95.37); 176 of 176 ordinary, 104 of 110 close beats as the model; 7.00 nJ | Estimated | 286 random DS2 beats, weighted | RES/ds2_transistor_sample_v2.txt | Front end from the model |
| Retrained weights, ten chips | 94.48 % mean, 93.69 % worst | Modelled | same ten chips | RES/ds2_chips_v2.txt | Assumed distributions |
| The same with the feature errors measured on six front ends | 94.48 % mean, 93.70 % worst | Modelled | same ten chips | RES/ds2_chips_v2_mm.txt | Six chips, one beat |
| Classifier as drawn, 12 beats | 12 of 12 store the largest current; 10 of 12 the class of the schematic | Measured | DS1, many close decisions; final drawing with the real start driver | FX/log10/clspex15_0.txt to 2 | Typical corner |
| Classifier on transistors in the corners | 92 of 94 beats as the corner model | Measured | 28 slow, 11 each typical, fast, sf, fs, fast 45 °C, slow 20 °C; final netlist, real start driver and wire | RES/clscor_v11.txt | Matched trim at 37 °C |
| Mixed corners sf / fs | 95.02 / 95.16 % on DS2 | Modelled | 11 beats each for the feature shift | RES/crossscore.txt | Typical classifier model |
| Fast silicon 45 °C / slow silicon 20 °C, trim of 37 °C | 94.01 / 94.75 % on DS2 | Modelled | 11 beats each | RES/tempscore_ff.txt, tempscore_ss.txt | Feature scatter would give 92.62 / 94.68 % |
| Retrained weights against transistors | 47 of 48 same class, 7.09 nJ mean | Measured | DS1 beats, 29 of them close | RES/cls_DS1w_*.npz | Typical corner |
| Complete circuit, corrected netlist | 4 of 4 as model, 3 of 4 as annotated; 6.82 to 7.79 nJ, 14.6 to 14.8 nW idle | Measured | One beat per class | RES/mono_fix.txt | Weights of 26 December |
| Ten simulated chips, old model | 94.42 % mean, 93.63 % worst | Modelled | same chips | RES/ds2_real_trigger_chips.txt | Overstated |
| Complete netlist | 4 of 4 as model, 3 of 4 as annotated | Measured | One beat per class | RES/mono_final.txt | Four beats |
| Energy per beat | 18.76 nJ mean, 17.96 median | Calculated | Idle power × RR + classification | RES/ds2_full_report.txt | No start-up |
| Idle power | 14.6 nW measured, 14.75 used | Measured | Complete netlist | RES/mono_final.txt | Typical corner |
| Classification energy | 6.90 nJ mean, 9.68 max; corrected netlist 6.92 and 9.67 | Measured | 286 beats | RES/ds2_transistor_sample.txt | Typical corner |
| Average power | 23.5 nW | Calculated | 11.01 hours | RES/ds2_full_report.txt | Typical corner |
| Answer after the R peak | 125.1 ms median | Modelled | All beats | same | – |
| Missed / false triggers | 147 / 126 | Modelled | All beats | same | 11 µV noise |
| Slow corner, corrected netlist, old classifier model | 95.17 %; 90.48 and 87.24 % with the slow detector | Modelled | Measured corner effects | RES/trig/cormodel_ss.txt | One condition |
| Slow corner, refitted model | 95.24 %, retrained weights 95.00 %; with the slow detector 90.33 and 87.10 %, retrained 90.70 and 87.80 % | Modelled | 49,579 beats, corner model checked on 28 windows | RES/corscore_ss.txt | One condition |
| Fast corner, corrected netlist, old classifier model | 95.49 % | Modelled | Measured corner effects | RES/trig/cormodel_ff.txt | One condition |
| Fast corner, refitted model | 94.56 %, retrained weights 95.53 % | Modelled | same | RES/corscore_ff.txt | One condition; 13.1 nJ per classification |
| Slow corner, final blocks | 94.98 % | Modelled | Corner model with v10 triggers, retrained weights | RES/corscore_ss_v10.txt | One condition |
| Fast corner, final blocks | 95.00 % | Modelled | same | RES/corscore_ff_v10.txt | One condition; about 37 nJ per beat |
| Front end as drawn | DS1 95.73 %, DS2 95.28 %; FIRE 2.3 and 3.1 ms later | Modelled from measured shifts | Two windows with wiring capacitance | RES/delay_pex.txt | Typical corner |
| Supply rails as drawn | 6 of 6 decisions unchanged, 0.08 µA | Measured | Transistor classifier | FX/log10/rails.txt | Typical corner |
