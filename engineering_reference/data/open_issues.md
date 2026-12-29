| No | Kind | Issue | Consequence | Needed | Risk |
| O1 | Missing evidence | No measured ReRAM statistics of SKY130 used; spread from another process | Calculated: harmless up to about 6 µS; at 10 µS the mean chip loses 2 points and V recall varies from 25 to 96 % | Data of Didin et al. or own test structures; repeat ten chips | High |
| O2 | Not designed | Programming drivers, selection, verify loop | Weights cannot be written | Circuit design | High |
| O3 | Circuit | Detector misses or delays small beats at 830 mV in the slow corner | 4 to 7 % of beats lost, DS2 87 to 90 % | Comparator change, higher supply, or narrower specification | High |
| O4 | Layout | Extractor drawing loses 10 to 19 % of small features, delays off | Not usable | Second drawing from compact cells | High |
| O5 | Method | Feature set and network size chosen with DS2 in view | Possible optimistic bias | Repeat on DS1 folds; second database | High for a paper |
| O6 | Performance | S recall 51.7 % (42.7 % without record 232), with the retrained weights 34.0 % (37.3 %); F recall 17.5 and 18.6 % | Not usable for these classes | Class weighting chosen on DS1; new rhythm feature; more data | High for a paper |
| O7 | Performance | S recall between 7 and 86 % over ten chips (retrained 9 to 79 %); mean accuracy 93.93 %, retrained 94.48 %, worst 93.69 % | Chips behave differently | Calibration of five bias cells per chip: recovers about half of the loss in the model (Section 22.10); needs test access and programming | Medium |
| O8 | Not designed | Storage and measurement of trim codes | Detector needs trim in corners | Tester procedure, fuses or ReRAM bits | Medium |
| O9 | Missing evidence | Complete netlist never started from 0 V | Start-up of the whole chip unproven | Start-up run in corners | Medium |
| O10 | Missing evidence | Complete netlist: only single beats, typical corner | No statistics, no sequence of beats | Several beats, corners | Medium |
| O11 | Missing evidence | Noise of front-end followers, timers and of the decision circuit not simulated (classifier blocks done, harmless, Section 17.5) | Unknown extra errors at close decisions | Noise analysis | Medium |
| O12 | Missing evidence | No mismatch in the complete front end | Offsets may add | Monte Carlo of the front end | Medium |
| O13 | Missing evidence | Resistance of the supply and of the wires between blocks (arrays calculated, harmless, Section 17.4) | Voltage drop at 1.4 mA pulses unknown | Routing, then extraction with resistance | Medium |
| O14 | Missing evidence | Electrode impedance, protection diodes, motion | Input behaviour unknown | Electrode model, ESD design | Medium |
| O15 | Circuit | R amplitude (F8) compressed in the slow corner, gain 0.53 | Changes F8, small effect on accuracy | More headroom in the follower | Low |
| O16 | Circuit | Fast corner: about 36 nJ per beat, classifier 13 nJ | Energy goals missed there | Lower classifier bias in fast corner | Low |
| O17 | Closed 28 December | Robustness table for damaged cells made with earlier weights | Repeated with the refitted model and the weights of 28 December: same conclusions | – | Closed |
| O18 | Unverified | Numbers marked † in the literature tables | Secondary sources | Read the originals | Medium for a paper |
| O19 | Unverified | Volume and pages of reference [18]; the Crossref record also has only the early-access pages 1 to 12 | Incomplete citation | Check at the publisher | Low |
| O20 | Missing file | Scripts of two early detector studies were in a temporary folder and are lost | Results cannot be reproduced | None; do not cite them | Low |
| O21 | Unverified | Why complete runs differ from the model by up to 30 mV | Unknown error source | Runs with one condition changed at a time | Low |
| O22 | Claim | Priority ("first") claims; EKGNet [15] already has an ADC-free chain on silicon | Not defensible | Systematic search before any claim | Medium for a paper |
| O23 | Documentation | F6 name and high-pass comment outdated (the repository README now points to this reference) | Confusion | Edit | Low |
| O24 | Closed 28 December | Retrained weights had no transistor evidence on DS2 | 286 DS2 beats: 280 as the refitted model, 95.19 % (95.00 to 95.37), 7.00 nJ (Section 22.9 of A); netlist exported | – | Closed |
| O25 | Closed 28 December | The refit covered only the typical corner | Repeated for the slow and fast corner (Section 22.7): 28 of 28 beats as the transistors in both; DS2 95.00 and 95.53 % with the retrained weights, typical triggers | – | Closed |
| O26 | Modelling | The refitted model holds inputs constant outside the range of its 16 calibration beats (3.2 % of DS2 beats) | Current errors of several µA on unusual beats; at most 0.14 points of accuracy | Calibration beats at the ends of the input range (DS1) | Low |
| O27 | Circuit | Slow corner: F5 jumps by 40 to 230 mV at the wake-up when the stored P-wave level is above about 400 mV | Fewer than 0.1 % of beats | Higher gate voltage or a complementary read switch | Low |
