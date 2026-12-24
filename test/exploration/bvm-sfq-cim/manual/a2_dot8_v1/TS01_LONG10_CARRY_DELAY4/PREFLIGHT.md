This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: TS01_LONG10_CARRY_DELAY4
base_head: c4c8ea5a5f71e24be47490ee725b062c5c872383
physical_review: PENDING

Can data and carry be separated by the specified sJTL paths with the existing COUNT budget?
One continuous JoSIM solve. Parent A5_LONG10_COLLISION_PROBE / 20261224_120138_cRtEQd at 236dde89eccbf8ecc6f27a764e43f520ed3e6c78.
Restore exact A5 connectivity by collapsing only the inserted stages before
the six designated CB inputs. Identical existing devices, initial conditions,
loads, J1221, terminal resistors, ten includes, 5571111111 reducer and PWL.
Each new sJTL is the unchanged single-JJ cell including its 190 uA bias.
Insertions (CB, old node, new node, count) [('XLA_CB_CARRY_B1', 'LA_CARRY_MID_B1', 'LA_TS_CARRY_B1', 4), ('XLA_CB_CARRY_B2', 'LA_CARRY_MID_B2', 'LA_TS_CARRY_B2', 4), ('XLA_CB_CARRY_B3', 'LA_CARRY_MID_B3', 'LA_TS_CARRY_B3', 4), ('XLB_CB_CARRY_B1', 'LB_CARRY_MID_B1', 'LB_TS_CARRY_B1', 4), ('XLB_CB_CARRY_B2', 'LB_CARRY_MID_B2', 'LB_TS_CARRY_B2', 4), ('XLB_CB_CARRY_B3', 'LB_CARRY_MID_B3', 'LB_TS_CARRY_B3', 4)]
Expanded partition {'local_A': 759, 'local_B': 759, 'reducer': 286}, total 1804 JJ.
Both Local carry depths [9, 9, 11, 1, 1, 1, 1, 1, 1]. Column additions C0..C3
[0, 0, 0, 0]. Unchanged outputs and S2 control loads.
Weights [[15, 14, 13, 1], [3, 6, 13, 15]], programmed once. Inputs [[[13, 12, 11, 5], [10, 13, 15, 14]], [[15, 15, 15, 15], [15, 15, 15, 15]], [[0, 0, 0, 0], [0, 0, 0, 0]]].
No reset or repowering. Theoretical outputs only [1024,1200,0].
Use the original dense and silent branches, final zero and registered
controls. See WRITE_INDEX.csv, stimulus.inc, EVENT_INDEX.csv for polarity,
timing and per-module checkpoints. {'period': 1530, 'first_count': 400, 'B_skew': 400, 'plane': 360, 'count_to_read': 180, 'ctrl': 90, 'sample_a_to_b': 400, 'sample_b_to_reduce_read': 400, 'reduce_read_guard': 400}
.tran 0.01p 6100p 0 0.01p 0

All 344 A5 probes plus 140 non-loading traces. Required focus B1..B3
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
for paired A/B full COUNT intervals. Shared signals displayed once.
See PLOT_GROUPS.json. No smoothing, interpolation or decimation.

QA requires exact input hashes, clean solver exit and log, 485 ordered
finite columns, native monotone time, 1e-5 grid residual, only registered
gap 0.17 to 0.19 ps, PWL tolerance 1e-12 A, source markers, plot values,
hashes and registration. Keep results/<ID>/raw.csv, logs, snapshots and
plots. Preserve failed output; no solver retry, sweep, diagnosis or parameter
change. Missing evidence means UNKNOWN. No integration, event counts,
phase processing, convergence test, physical review or acceptance here.
STOP / AWAITING_SCIENTIFIC_REVIEW.
