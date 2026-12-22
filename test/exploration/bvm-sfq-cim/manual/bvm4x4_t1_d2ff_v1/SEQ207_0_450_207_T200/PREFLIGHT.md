This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: SEQ207_0_450_207_T200
base_head: 8f5b9a5cc7c145de27d3b8b8714b1c0fd0b331f6
physical_review: PENDING

Exploration R3. User authorized one continuous JoSIM transient in V2, one
condition, one deck. The previous pending proposal is now authorized for
execution only. Freeze the actual clean input HEAD via v2 check and the v2
attempt plan. No additional startup, reset, write, tuning, sweep or repeat.

Question for later review: does the array retain its mixed weights and
process 207 → 0 → 450 → 207 with natural clearing between samples?
Theoretical labels only. No physical pass criteria, classification,
integration, thresholding or inferred switching. Convergence, sensitivity,
timing at pins and all physical outcomes UNKNOWN. Missing evidence limits
review to UNKNOWN. Scientific interpretation and follow-ups not authorized.

Source of truth: M207_T200 at base_head, server reference 20261222_161807_kUoj0h.
Keep the entire deck except .tran stop, and all ten sources_work files.
SOURCE_MANIFEST.json identifies model closure and tools. CASE_MANIFEST.json
binds exact inputs, R3 parameters, controls, expected arithmetic and plots.
C2 BVM 4×4, Local1221, Carry557111111, 747 JJ, ten T1, D²FF and result DFF
bits, four shared sources with ten receiver branches each. No device,
bias, polarity, load or pulse shape changes. Keep 12 ohm data terminations
at OUT_B0..9, SHIFT_SPILL and OVF_OUT. No intermediate SUM loads.

WRITE_INDEX.csv and stimulus.inc freeze one initial CLEAR then row writes
(WL/BL -400 then +400 µA, ground to named node), W=[3,6,9,12] R0..3,
C0 LSB. Both stored 0 and 1, silent S2, full S3, repeated S1/S4 controls.
Initial [350,390) ps. X=[10,6,9,5], [0,0,0,0], [15,15,15,15], [10,6,9,5].
COUNT P3..P0 at 400/800/1200/1600 ps + 1700 ps per subsequent sample.
Selected SE 0→row +480 µA total 1/5/1 ps. S2 has four silent slots.
READ +200 ps after each COUNT, SHIFT +100 ps after READ except P0,
DONE +100 ps after last READ, SAMPLE +100 ps after DONE. READ/SAMPLE
+1.2 mV 1/2/1 ps, SHIFT/DONE +1.033916924 mV 1/1/1 ps to ground.
Hold biases through stop. EVENT_INDEX.csv records 52 source events and
logical windows [next source or stop minus 40, same reference minus 10) ps.
Expected control receptions READ/SHIFT/DONE/SAMPLE 160/120/40/40.
No measured values in expected fields. PROBE_MAP.csv freezes 180 probes,
units and positive_from → negative_to directions for drives, mixed BVM,
quiet and active paths, storage, controls, overflow and outputs. All required.
P raw radians only. No phase transforms or same-JJ metrics registered.

.tran 0.01p 7200p 0 0.01p 0
V2 QA: unique input and run, verify hashes and snapshot, clean solver log,
exit 0, time + 180 unique ordered signals, all finite and strictly increasing
time from 0 to within 2 steps of stop (1e-8 ps tolerance), grid residual
≤1e-5 step on time rounded to 9 decimal ps, only [0.17,0.19] ps gap
(>dt+1e-8 ps). Native stored grid only. All 12 PWL currents within 1e-12 A.
PLOT_GROUPS.json: classic stacked dark, ten rows per state over [0,7200),
float64 exact joint plateau interiors only, bitwise round trip. All samples
of ten OUT plus SAMPLE_RESULT_B0 within ±60 ps of 2000/3700/5400/7100 ps
(left closed, right open). Min/max + 5% padding per state family and jointly
over all outputs. Verify HTML values, axes, markers and hashes, 96 MiB/page.
Preserve results/<ID>/raw.csv, snapshot, josim.log, run.txt, plots_*/ and
V2 checks, registry and publication. Verify registration and raw identity.
Retain failures. Postprocessing only on same raw. No ZIP or external grant.
STOP / AWAITING_SCIENTIFIC_REVIEW.
