This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: A4_LONG9_S2_SEQ1026_990_1026
base_head: 1310dc92aea8e01bab8f90eda763d2d2a9749d42
physical_review: PENDING
diagnostic_authorization: SCIENTIFIC_REVIEW_AUTHORIZED

A4 targeted exploration, one continuous JoSIM transient. No rerun, search,
topology or device change. Prior A3 input 2a270c65b14434ece41d20b19d36b8b03f438d05.
Question for joint review: are the directed partial words, carries and
resource owners preserved in the S2 source schedule?
A/B unsigned weights [[15, 15, 15, 15], [3, 6, 9, 12]], inputs [[[3, 13, 14, 11], [13, 11, 14, 15]], [[9, 9, 9, 9], [15, 15, 15, 15]], [[7, 11, 13, 14], [5, 9, 14, 13]]].
Theoretical (A,B,sum) [[615, 411, 1026], [540, 450, 990], [675, 351, 1026]]. Only the declared stimulus and
stop differ. deck.cir except stop, all 10 sources, 1780 JJ and all 324
ordered probes fixed. C2 per-cell BQ, J1221, Local 557111111, reducer
5571111111 with carry-only B10. No intermediate 12 ohm shunts. Original
driver, two 747 JJ Locals and 286 JJ reducer. No 4x7 or direct-input
array baseline used. Conditions, positions and directions in
SOURCE_MANIFEST.json, PROBE_MAP.csv and PREDICTION.json.

One CLEAR at 15 ps, then 65/115/165/215 ps only for nonempty row writes.
C0 LSB. WL/BL -400/+400 uA, 1/9/1 ps. Selected SE 480 uA per row, 1/5/1 ps.
All current drives from ground into named nodes. No inter-task rewrite,
restart, reset or skipped clock. T1 bias +1.8 mV at 10 ps through stop.
Independent A/B READ, SHIFT, DONE, SAMPLE, REDUCE_READ unchanged: 1.2 mV
1/2/1 ps for READ and SAMPLE via 2 ohm/dcsfq2/jtl2, 1.033916924 mV
1/1/1 ps for SHIFT/DONE via jtl2. See stimulus.inc and WRITE_INDEX.csv.
.tran 0.01p 6100p 0 0.01p 0
COUNT_A 400 ps then II 1530 ps, B offset 400 ps.
Planes every 360 ps, READ +180, SHIFT or DONE +270. A/B sample and
reduction READ +1440/+1840/+2240 ps from A, 400 ps read guard.
Nominal nonzero peak +27.54 ps from reduction READ. Zero has no marker.
EVENT_INDEX.csv separates Local chain, Result and Reducer by transaction.
A single DONE has distinct chain and capture entries. A single SAMPLE
also triggers ACCEPT. Windows never clip at unrelated resource edges.

Mechanical QA: frozen runner, source hashes, solver exit 0, clean log,
raw.csv unchanged and finite with time + 324 unique probes. Original
V2 native grid checks, monotone 0 to stop within two steps (1e-8 ps
tolerance), <=1e-5 step residual, sole allowed gap [0.17,0.19] ps.
All 24 drive currents within 1e-12 A of PWL. Pinned voltage source times.
Classic stacked dark state pages full time, joint exact plateau merging
only, 17-digit roundtrip. One OUT page per read [-60,+60) ps, shared
voltage axis. Check all displayed samples, labels, 5% axis pads and hashes.
Preserve results/<ID>/raw.csv, snapshots, traces, logs, registration and
gallery. Repair postprocessing only against the retained raw. No ZIP/Drive.

Read-only evidence only per CASE_MANIFEST.json diagnostics and frozen
a4_rules.json, a4_reference.json. Same signed native time axis. State
windows [end-40,end-10) ps plus hold to next relevant operation. Full
BVM retention and read disturbance from 350 ps. Compare slot areas to
predicted input/carry counts within 0.10 Phi0. Port-specific thresholds
in manifest, no adjustment on A4. Missing data never imply zero. No JJ
phase, QB individual output, transmission, margin, or physical verdict.
A diagnostic disagreement is not a solver failure. Retain all evidence.
No new action implied by this run. STOP / AWAITING_SCIENTIFIC_REVIEW.
