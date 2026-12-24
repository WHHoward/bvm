This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: A5_LONG10_COLLISION_PROBE
base_head: 52208c8bfbd3de2b10d1f7df6f30d715417e3994
diagnostic_authorization: SCIENTIFIC_REVIEW_AUTHORIZED
physical_review: PENDING

A5 probe-only replay of A4_LONG10_S2_SEQ1024_1200_0 / 20261224_104811_zd1FN7 at a10108eab1b646d4f1d4d0213af6dfdbf90bcf21.
One continuous transient. Determine whether the recorded discrepancy
reappears and collect evidence. No mechanism claim or formal acceptance.
Only 20 .print lines added before .end. All parent active devices, wiring,
ten includes, J1221, both Local carry chains, 5571111111 reducer, biases,
control and data loads identical. 1780 JJ. All 324 original probes retained.
No new component or load. See PROBE_MAP.csv for orientation and units.
Direct device P(JJ|instance) and V(JJ|instance) use the same endpoints,
CB BJ1 1 to 0, BJ2 2 to 3, T1 B_J1 N2 to 0. L4 from 4 to shared node,
L1 from input to N1. Raw phase in radians. See docs/research/METRIC_SPEC_V2.md.
S2 schedule, weights [[15, 14, 13, 1], [3, 6, 13, 15]], inputs [[[13, 12, 11, 5], [10, 13, 15, 14]], [[15, 15, 15, 15], [15, 15, 15, 15]], [[0, 0, 0, 0], [0, 0, 0, 0]]].
One program only, all three tasks unchanged. No reset or re-bias.
Inherited timing {'period': 1530, 'first_count': 400, 'B_skew': 400, 'plane': 360, 'count_to_read': 180, 'ctrl': 90, 'sample_a_to_b': 400, 'sample_b_to_reduce_read': 400, 'reduce_read_guard': 400}. Exact PWL and writes byte-identical.
.tran 0.01p 6100p 0 0.01p 0
Display windows (tx, plane, start, end) ((1, 3, 790, 900), (1, 1, 1510, 1620), (2, 3, 2320, 2430)), half-open ps.
Four stacked views per window. Common axes per family and unit, no
interpolation, smoothing, decimation or fitting. All native samples.
Mechanical QA: exact input closure, clean log, solver exit 0, 345 ordered
finite columns, monotone native grid with [0.17,0.19] ps gap only, V2
1e-5 step residual and 1e-12 A current tolerance, plots and raw hashes.
Keep results/<ID>/raw.csv, logs, plots and V2 registration. No new solve
after valid raw. No automatic retries, parameter changes or sweeps.

Separate owner-authorized read-only diagnostics, no circuit changes.
Compare original and new 324-signal projections on identical native grids.
Use display windows AND full COUNT slots [T,T+180) ps. Signed trapezoids
on actual time, Phi0=2.067833848e-15 Wb. Preserve native rad, unwrap each
JJ separately and compare signed delta/(2*pi) with its device voltage area.
Report residuals, forward/reverse excursions, peak locations and branch
current extrema. Inherited A4 area screen +/-0.10 Phi0 and fixed A3 current
bands in parent rules, full [end-40,end-10) checkpoints. No SFQ counts
from threshold regions, peaks, net winding or area. Same-JJ agreement
alone cannot establish downstream reception. Mechanism, margin and
convergence UNKNOWN. STOP / AWAITING_SCIENTIFIC_REVIEW.
