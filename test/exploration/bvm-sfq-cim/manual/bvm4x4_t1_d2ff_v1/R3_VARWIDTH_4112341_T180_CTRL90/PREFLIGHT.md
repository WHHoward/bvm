This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: R3_VARWIDTH_4112341_T180_CTRL90
base_head: 00e8b4d7256b4165a69c55cd02597ee651d45c4d
physical_review: PENDING

Exploration under the owner's open-study authorization for a small number
of candidate-specific characterizations. Exact matrix: ONE continuous R3
transient at ONE timing, input and bias condition. No follow-up, reset,
sweep, new grant or extrapolation. Freeze the clean input SHA via V2.
The control-only candidate shortens the number of issued planes for narrow
digits. Can the retained mixed word support a full-width 1, a one-plane 1,
a one-plane 0, then two-, three-, four- and one-plane words? This is a
question for later review. No automatic physical verdict.

Parent SEQ207_0_450_207_T180_CTRL90, 20261223_101240_GD5HEP, inputs
5f6f3e437f52c4b6e0df11201b2ba15dc6624007. Preserve the parent deck except
the .tran stop, all ten cells, JJ models, all parameters, pulse widths,
polarities, controls, biases and terminations. C2 4x4, Local1221, carry
557111111, 747 JJ, ten T1, ten D2FF and ten result DFF. Each of the four
shared controls drives ten branches. OUT_B0..9, SHIFT_SPILL and OVF_OUT
retain 12 ohm loads. See SOURCE_MANIFEST.json for closure and tools.
All 180 signals in PROBE_MAP.csv required, with endpoints and units.
Keep raw phase in rad. No phase conversion, decoding, thresholding,
integration, convergence claim, timing fit or assumed successful delivery.

Clear then write once per WRITE_INDEX.csv. WL/BL ground to node, -400
then +400 uA. Weights [3,6,9,12], C0 LSB, both stored 0 and 1. Initial
window [350,390) ps. Uniform row values [1,1,0,3,7,15,1] with declared
widths [4,1,1,2,3,4,1]. Keep all planes within each declared width,
including SE-off zero. Expected words [30,30,0,90,210,450,30], theoretical
only. Starts [400,1930,2380,2830,3640,4810,6340] ps. COUNT MSB first every
360 ps, READ after 180 ps, SHIFT after another 90 ps except on final
plane, then DONE instead. SAMPLE 90 ps later, 90 ps guard before reuse.
SE 0 to selected row +480 uA 1/5/1 ps, READ and SAMPLE +1.2 mV 1/2/1 ps,
SHIFT and DONE +1.033916924 mV 1/1/1 ps to ground. Bias held throughout.
EVENT_INDEX.csv records 55 operations. Checkpoints [next source or stop
minus 40, same reference minus 10) ps. Expected READ/SHIFT/DONE/SAMPLE
control receptions [160,90,70,70]. Only stimulus and schedule vary.

.tran 0.01p 6790p 0 0.01p 0
V2 QA on raw.csv: immutable snapshots and hashes, zero exit and clean
solver log, time and all 180 ordered unique signals finite, strictly
increasing time from 0 to within 2 steps of stop (1e-8 ps tolerance).
Only 0.17 to 0.19 ps interval may exceed dt by more than 1e-8 ps. Grid
residual <=1e-5 step after rounding ps to 9 decimals. All 12 PWL currents
checked at stored times to 1e-12 A. Native grid, no resampling.
Ten default dark classic stacked pages, one signal per row per plot.
T1/D2FF/result over [0,6790), separate ranges, exact joint constant
plateaus with lossless interior compression. OUT and SAMPLE_RESULT_B0
keep every point in [sample-60,sample+60) for [1840,2290,2740,3550,
4720,6250,6700]. Joint voltage range plus 5 percent. Verify values,
events, axes and hashes. 96 MiB/page bound. Keep results/<ID>/raw.csv,
snapshot, josim.log, run.txt, plots_*/, mechanical QA, registration and
default gallery. Retain failures. Only audited inputs and run index to
GitHub. Missing evidence and physical behavior UNKNOWN.
STOP / AWAITING_SCIENTIFIC_REVIEW.
