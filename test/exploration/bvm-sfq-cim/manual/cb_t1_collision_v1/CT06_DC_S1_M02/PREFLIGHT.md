This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: CT06_DC_S1_M02
base_head: 9478fb93325ca38766e15161611740441495b345
diagnostic_authorization: SCIENTIFIC_REVIEW_AUTHORIZED
physical_review: PENDING

CT-V1 single independent transient at 0.01 ps, 0..1000 ps, all samples.
Source TS07_LONG10_CARRY_DELAY1/20261224_162750_x4J2CW at 4e93c81f699a8b48e7bd71ed934ef32e9df88a45. See SOURCE_MANIFEST.json and sources_work.
B1 SUM retains jtl2 -> D2FF. B0 D2FF Q_SHIFT -> jtl2 -> SHIFT CB
remains connected and inactive. B1 Q_SHIFT still feeds the B2 shift arm.
B1 Carry retains the complete TS07 six sJTL -> CB -> B2 T1 chain.
B1 and B2 retain the original READ branches behind an ideal common source.
SHIFT, DONE and SAMPLE are held low. Preserve the B0/B1 Result paths.
Fixture 12 ohm shunts only at the remote cuts: quiet B0 SUM JTL input,
quiet B2 last column sJTL input, B0/B1 output JTL ends, B2 SUM JTL exit
and first B2-to-B3 sJTL exit. No equivalence claim for cut boundaries.
No BVM array, reducer, other bits or other ideal-source fanout branches.
Data and Carry each reuse a 2 ohm feed, dcsfq2 and jtl2 followed by
the respective original single-JJ final stage. The last sJTL output
is the actual CB input. There is no direct voltage drive at the merge.
{'counts': {'CB': 6, 'sJTL': 10, 'jtl2': 19, 'D2FF_FIG11_PROTO': 2, 'THmitll_DFF': 2, 'dcsfq2': 6, 'T1': 2}, 'jj_per_instance': {'sJTL': 1, 'CB': 2, 'dcsfq2': 3, 'jtl2': 2, 'T1': 11, 'THmitll_DFF': 7, 'D2FF_FIG11_PROTO': 10}, 'JJ': 134}
Theoretical only {'s': 1, 'data_ps': [500], 'carry_ps': [498.0], 'preset_ps': [200], 'read_ps': 800, 'Nd': 1, 'Nc': 1, 'target_interval_ps': -2, 'correction_fs': 0, 'interval_kind': 'C-D', 'count_state': 1, 'carry_count': 1, 'sum_count': 1, 'after_read': 0, 'count_end_B2_expected': 1}
PWL voltage 1.2 mV 1/2/1 ps, positive source to ground. READ at 800 ps.
Bias ramps retained, ideal sources held through end. No forced initial state.
Zero-program and active controls via independent CT01 and CT02 S0/S1 cases.
Preload [180,400), static [400,460), formal [460,650), settled [720,780),
readout [800,930), final [940,990) ps. Trigger markers exclude quiet windows.
CT01/02 serve as single-launch timing anchors. Same-path source target 20 ps.
For paired launches subtract the isolated C-D delay skew at matched s.
Calibration provenance {'state': 1, 'correction_fs': 0, 'data_delay_fs': 24750, 'data_reference': '20261224_171137_jsUYa8', 'carry_delay_fs': 24750, 'carry_reference': '20261224_171329_NEzlLz'}. Actual peaks stored separately.
Required nonloading traces and signs in PROBE_MAP.csv. Missing evidence UNKNOWN.
Keep results/<ID>/raw.csv, logs and three native stacked pages in V2.
Mechanical: solver exit zero and clean log, 185 ordered finite columns,
monotonic samples, step residual <=1e-5, registered 0.17..0.19 ps gap only,
PWL error <=1e-9 V, independent plot roundtrip, input and raw digests.
Read-only platform checks only. L9 initial band uses A4 T1 centers
20.274/191.4931 uA +/- one third separation, all samples. Check receiver
and quiet ports separately. Candidate times: native positive maxima in
>=0.30 mV regions on actual last sJTL outputs (first maximum on tie).
Independent launch evidence: driver/JTL/last-stage phase (unwrap raw rad),
paired signed V trapezoids on identical times / Phi0 2.067833848e-15 Wb,
net turns and terminal area within 0.20 of expected, phase-area difference
<=0.03; ordered activity, no extra winding. No conversion of any single
metric to SFQ count. No formal physical acceptance, margin, convergence,
or mechanism judgment. Stop on platform faults. No automatic retries,
parameter tuning, additional solves or scans. AWAITING_SCIENTIFIC_REVIEW.

CT06 dual-input matrix. Independent cold start. Reference S0/S1 CT05 Z00.
Keep full [450,650) ps stacked traces with initial viewport [500,580).
Same minimum axes per view and unit, expanding only if needed.
Interval from signed Carry minus Data positive activity peak times.
Keep all candidate peaks. Missing or ambiguous pairs are UNKNOWN.
Only a platform configuration or initialization fault pauses other cases.
Count/output anomalies and load interaction are retained, never retried.
