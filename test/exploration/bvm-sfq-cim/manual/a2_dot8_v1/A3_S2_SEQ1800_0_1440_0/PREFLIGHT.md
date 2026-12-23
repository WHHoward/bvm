This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: A3_S2_SEQ1800_0_1440_0
base_head: 6257e2fa0f98a4800907a04d016bba028c8c4ac3
physical_review: PENDING

A3 S2 exploration. Exactly one continuous JoSIM solve here.
Question for owner review: can the unchanged A2 pipeline sustain the
dense/zero schedule and keep four independent transactions paired?
A3_S2_SEQ1107_990_1107 / 20261223_213535_3mKCwS
Circuit inputs 2a270c65b14434ece41d20b19d36b8b03f438d05
BVM-Sim V1.2a eb974b40059423d82cf608d8cfaa92e4bbca4b21
Pre-solve record commit a95fe6146879fe8b8b0c5bd015ce70a3f1969556
Frozen absolute predictions in PREDICTION.json, with hashes and origin
+400 ps relative to the model. No retrospective fit or physical claim.

Same circuit, S2 timing and 324 signals as the parent. Only the weight
pattern, four input vectors per bank and total duration change. Same C2 / Local1221 / Carry557111111 and reducer Carry5571111111.
Two 747 JJ Locals and one 286 JJ reducer, total 1780. No extra DFFs.
Result DFF -> original jtl2 -> same-bit CB, B10 carry only. Retain 12 ohm
loads on final outputs, SHIFT_SPILL and overflows only. Retain 2 ohm
receiver feeds. Device, include, tool and pin identities in deck.cir,
sources_work, CASE_MANIFEST.json, SOURCE_MANIFEST.json and PROBE_MAP.csv.
Independent A/B READ, SHIFT, DONE, SAMPLE sources (10 receivers each)
and REDUCE_READ (11). T1 rails +1.8 mV from 10 ps to stop, all internal
biases unchanged. Program once using WRITE_INDEX.csv at 15/65/115/165/215 ps.
WL/BL -400 then +400 uA, 1/9/1 ps. Per selected row SE +480 uA, 1/5/1 ps.
All current drives from ground to the named nodes. READ/SAMPLE and
REDUCE_READ +1.2 mV 1/2/1 ps. SHIFT/DONE +1.033916924 mV 1/1/1 ps.
Stimulus frozen in stimulus.inc. No reset, restart, rewrite or sweep.

Weights by row [[15, 15, 15, 15], [15, 15, 15, 15]], C0 LSB. Inputs per task [[[15, 15, 15, 15], [15, 15, 15, 15]], [[0, 0, 0, 0], [0, 0, 0, 0]], [[15, 15, 15, 15], [9, 9, 9, 9]], [[0, 0, 0, 0], [0, 0, 0, 0]]].
Theoretical A/B pairs 900/900, 0/0, 900/540 and 0/0. OUT 1800, 0, 1440 and 0.
Zero transactions keep every clock and slot. No data peaks expected for 2 or 4.
Keep all 32 weights, B10, OVERFLOW, SHIFT_SPILL and both Local interfaces
for subsequent review of reset-free reuse, 90 ps spacing and concurrency.
.tran 0.01p 7630p 0 0.01p 0
Absolute ps. COUNT P3 A [400, 1930, 3460, 4990], B [800, 2330, 3860, 5390], II 1530, B skew 400.
Planes separated by 360, READ +180, SHIFT or DONE +270 per plane.
SAMPLE_A [1840, 3370, 4900, 6430], SAMPLE_B [2240, 3770, 5300, 6830], REDUCE_READ [2640, 4170, 5700, 7230].
A to B, B to read and read guard each 400 ps. Predicted nonzero OUT
peaks [2667.54, None, 5727.54, None] ps are nominal only. They do not imply recovery.
Weight checkpoint [350,390) ps. EVENT_INDEX.csv has 116 module rows.
Local SAMPLE and reducer ACCEPT use the same trigger, not two pulses.
Check [reservation end -40, -10) ps per module, and optionally near the
next related operation for a long hold. Never clip at another module's
trigger. Boundary pairs in the prediction include quiet and active SE.
No thresholds or state decoding. Observed and measured fields stay empty.

Mechanical QA only: exit 0, clean log, immutable staged inputs, raw hash,
ordered unique time + 324 probes with units and orientations, finite
monotone native time starting at 0 and ending within two steps of stop
(tolerance 1e-8 ps), grid residual <=1e-5 step after rounding to 9 decimal
ps, only [0.17,0.19] ps gap. Check all 24 drive currents against PWL within
1e-12 A. Check all nine ideal control source schedules statically. Receiver
waveforms are not a substitute for source times. No phase or pulse inference.
Classic dark stacked, 3 full storage pages with exact joint plateau merging
and float64 readback, 4 OUT pages [REDUCE_READ-60,+60) ps with 11 OUT and
REDUCE_READ_B0. Common output scale and shared A/B state scale. 5% padding,
96 MiB/page. Validate values, trigger markers, layout, axes and source hashes.
Retain results/<ID>/raw.csv, snapshots, logs, QA, registration and publication.
No repeat solve, ZIP, upload, tuning, new case or scientific acceptance.
Preserve valid raw on failures. Bridge only by a single exact registration pin.
Electrical margins, function and convergence UNKNOWN. AWAITING_SCIENTIFIC_REVIEW.
