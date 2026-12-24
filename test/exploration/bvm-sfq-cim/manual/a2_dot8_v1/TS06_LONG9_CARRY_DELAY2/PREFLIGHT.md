This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: TS06_LONG9_CARRY_DELAY2
base_head: 0046dc877e6267a44709a8bcf6131699ba66f9f7
physical_review: PENDING

Can data and carry be separated by the specified sJTL paths with the existing COUNT budget?
One continuous JoSIM solve. Parent A5_LONG9_COLLISION_PROBE / 20261224_115440_45kl7O at 2f2f707fc044a0c934755a685fa6b69e07d5c7b2.
Restore exact A5 connectivity by collapsing only the inserted stages before
the six designated CB inputs. Identical existing devices, initial conditions,
loads, J1221, terminal resistors, ten includes, 5571111111 reducer and PWL.
Each new sJTL is the unchanged single-JJ cell including its 190 uA bias.
Insertions (CB, old node, new node, count) [('XLA_CB_CARRY_B1', 'LA_CARRY_MID_B1', 'LA_TS_CARRY_B1', 2), ('XLA_CB_CARRY_B2', 'LA_CARRY_MID_B2', 'LA_TS_CARRY_B2', 2), ('XLA_CB_CARRY_B3', 'LA_CARRY_MID_B3', 'LA_TS_CARRY_B3', 2), ('XLB_CB_CARRY_B1', 'LB_CARRY_MID_B1', 'LB_TS_CARRY_B1', 2), ('XLB_CB_CARRY_B2', 'LB_CARRY_MID_B2', 'LB_TS_CARRY_B2', 2), ('XLB_CB_CARRY_B3', 'LB_CARRY_MID_B3', 'LB_TS_CARRY_B3', 2)]
Expanded partition {'local_A': 753, 'local_B': 753, 'reducer': 286}, total 1792 JJ.
Both Local carry depths [7, 7, 9, 1, 1, 1, 1, 1, 1]. Column additions C0..C3
[0, 0, 0, 0]. Unchanged outputs and S2 control loads.
Weights [[15, 15, 15, 15], [3, 6, 9, 12]], programmed once. Inputs [[[3, 13, 14, 11], [13, 11, 14, 15]], [[9, 9, 9, 9], [15, 15, 15, 15]], [[7, 11, 13, 14], [5, 9, 14, 13]]].
No reset or repowering. Theoretical outputs only [1026,990,1026].
Use the original active and quiet branches, TX1/TX3 P0 comparison and registered
controls. See WRITE_INDEX.csv, stimulus.inc, EVENT_INDEX.csv for polarity,
timing and per-module checkpoints. {'period': 1530, 'first_count': 400, 'B_skew': 400, 'plane': 360, 'count_to_read': 180, 'ctrl': 90, 'sample_a_to_b': 400, 'sample_b_to_reduce_read': 400, 'reduce_read_guard': 400}
.tran 0.01p 6100p 0 0.01p 0

All 344 A5 probes plus 155 non-loading traces. Required focus B1..B3
on both sides, BQ L3 (individual) and MERGE voltage (shared), original
LINK_3 and CARRY_MID kept at the original locations. Actual CB inputs
in experiment.yaml; unchanged endpoints have one trace for both roles.
No additional fanout loads. See PROBE_MAP.csv for units and orientation.
Device P in rad and V reference the identical junction endpoints, including
BJ2 2 to 3. No inference from net phase, area or extrema.
Classic stacked, shared scales per family/unit. Overview covers 0..6100
including OUT, split by bit bank for page size. Only DFF and reducer state
pages merge exact constant interiors. All other pages retain every native
sample. Timing per Local service interval uses B0 control receivers;
all ten receivers in raw. Collision opens at the A5 zoom, autoscale x
for [T-10,T+360) for each collision and long carry window, including READ. Shared signals displayed once.
See PLOT_GROUPS.json. No smoothing, interpolation or decimation.

QA requires exact input hashes, clean solver exit and log, 500 ordered
finite columns, native monotone time, 1e-5 grid residual, only registered
gap 0.17 to 0.19 ps, PWL tolerance 1e-12 A, source markers, plot values,
hashes and registration. Keep results/<ID>/raw.csv, logs, snapshots and
plots. Preserve failed output; no solver retry, sweep, diagnosis or parameter
change. Missing evidence means UNKNOWN. No integration, event counts,
phase processing, convergence test, physical review or acceptance here.
STOP / AWAITING_SCIENTIFIC_REVIEW.

A5 LONG9 evidence reference 5df66a6b02efa06e705f7dce3758928a85cfa43b.
First and third Local A P0 theoretical words 615 and 675. No measured
results copied. Nine voltage source nodes other than bias are recorded.
READ source markers are not receiver arrival times. Timing READ pages
compare both raw sources to all twenty loaded clock pins by transaction.
No functional classification or pulse diagnostics.

Reference TS03_LONG9_CARRY_DELAY4 / 20261224_142609_hmsHCd at 0f5ef66cfe8d86fee183a0d2e84e0754bb9a82e1. Same six Carry CB inputs as the
four-stage reference. Two new sJTL per path after the original Carry tail.
No data delay. Confirm the unchanged stimulus and 499 TS03 signal names.
Long carry windows (COUNT ps, Local, theoretical word) ((3010, 'A', 540),).
Record voltage sources separately from all ten loaded READ pins per Local.
Timing pages include propagation beyond the source boundary. All labels
are theoretical, no physical inference or additional solves authorized.
