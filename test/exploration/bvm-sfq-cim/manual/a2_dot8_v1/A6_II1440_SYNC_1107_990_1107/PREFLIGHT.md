This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: A6_II1440_SYNC_1107_990_1107
base_head: 371354881b8998101581f28b313d35af02495df4
physical_review: PENDING
diagnostic_authorization: SCIENTIFIC_REVIEW_AUTHORIZED

Does each Local keep the old Result word separate from the new arithmetic at II 1440 ps?
One continuous transient here. Across the two named A6 cases only one solve
per case. Independent QB. No other condition, tuning or replay. Parent A2
3667d58861d84ad6247e3be4d7bfb70690f5e06d, A4 S3 operands c8144aadebdcdfdd1e3f00d606876f48d78c6092.
Same two 747 JJ 4x4 C2 Locals, separate per-bit BQ, J1221, Carry557111111,
ten T1, D2FF and Result DFF per Local. Direct jtl2 into 286 JJ 11-bit
reducer, Carry5571111111. No extra loads or buffers. 1780 JJ. B10 carry only.
Same 12 ohm outputs, controls, polarities, parameters, 10 sources and
324 ordered probes with exact endpoints, directions and units in PROBE_MAP.csv.
No JJ phase or individual QB inference. Frozen .tran 0.01p 5920p 0 0.01p 0.

One initial CLEAR at 15 ps and writes at 65/115/165/215 ps, C0 LSB.
WL/BL from 0 to node -400/+400 uA 1/9/1 ps. SE 480 uA per selected row
1/5/1 ps. 1.8 mV T1 rails held after 10 ps. No reprogram, reset or bias change.
W = [[15, 15, 15, 15], [3, 6, 9, 12]]. X = [[[15, 15, 15, 15], [10, 6, 9, 5]], [[9, 9, 9, 9], [15, 15, 15, 15]], [[15, 15, 15, 15], [10, 6, 9, 5]]].
Theory only (A,B,sum) = [[900, 207, 1107], [540, 450, 990], [900, 207, 1107]]. Preserve zeros and all clocks.
Both COUNT P3 at 400,1840,3280 ps. Plane 360 ps, READ +180, SHIFT or DONE
+270. A SAMPLE, B SAMPLE, REDUCE_READ at +1440/+1840/+2240 ps.
Only those three source trains shift by 0 ps from the simultaneous case.
Final guard 400 ps. READ/SAMPLE 1.2 mV 1/2/1 ps, 2 ohm, dcsfq2, jtl2.
SHIFT/DONE 1.033916924 mV 1/1/1 ps via jtl2. See stimulus.inc for all edges.

Signed directions and native seconds only. EVENT_INDEX.csv covers 93 owner
slots, independent compute, Result, reducer, including coincident triggers.
Checks [end-40,end-10) ps and hold [end-10,next_related-10), initialization
[350,390) ps, both handoffs [[1650, 2440], [3090, 3880]], OUT [REDUCE_READ-60,+60) ps.
Use the A3 anchors and A4 thresholds in CASE_MANIFEST.json diagnostics,
every sample against its state center +/- one third of the separation.
Check stable and held words, controls, carries, quiet branches, 32 weight
states and terminal responses. Native signed voltage trapezoids within
0.10 Phi0 of prediction and segment flags are diagnostics only, not counts.
No physical interpretation from missing or ambiguous probes. Read-only
comparison after registration only. No SFQ gate, margin, cause, timestep
convergence, hardware acceptance or follow-up. All remain UNKNOWN.

Use the unchanged V2 runner, results/<ID>/raw.csv, josim.log and snapshot.
No overwrite. Zero exit, no warning, 325 columns, exact units and labels,
finite ordered native grid from 0 to within two steps of stop, tolerance
1e-8 ps, residual <=1e-5 steps, only [0.17,0.19] ps gap. All 24 current
PWLs within 1e-12 A. Check source and raw SHA before and after. Full
stacked dark state plots with only lossless joint plateau compression,
17-digit roundtrip and 5% shared axis pads. Three outputs and two focused
bit-2 windows use native samples. Side-by-side pair at identical absolute
times. No interpolation or resampling. No rerun on plotting failure.
Server-local registration, publication and index. Physical review PENDING.
