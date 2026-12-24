This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: CT15_DUAL_PWL_CB_D2_S1_T20000FS
base_head: 68aa80b5f3f575d4a8a46287330ca5d35c726b4b
diagnostic_authorization: SCIENTIFIC_REVIEW_AUTHORIZED
physical_review: PENDING

CT15: one cold .tran 0.01p 350p 0 0.01p 0. 128 JJ. Reference 4deb87b16938820b8dc8df5683b794878fe44212.
CT08 receiver cuts unchanged. Remove RCT_D/C and XCT_DC_D/C only. Separate ideal drives into jtl2.
8 unchanged includes. READ, SHIFT, DONE and SAMPLE silent. No readout/reset.
1.033916924 mV positive 1/1/1 ps. Distinct CT_D_DRV and CT_C_DRV nodes,
including coincident launches. No superposition. Theoretical only {'s': 1, 'preset_ps': [80], 'data_ps': [180], 'carry_ps': [200.0], 'delta_source_fs': 20000, 'delta_source_ps': 20.0, 'Nd': 1, 'Nc': 1, 'count_B1': 1, 'count_B2': 1, 'carry_count': 1, 'read_ps': 'N/A', 'sum_count': 'N/A', 'after_read': 'N/A'}.
Bias 50..75, preset 75..150, initial 150..165, formal COUNT 165..300,
diagnostic 165..330, final 300..340, tail 340..350 ps, half-open.
Keep results/<ID>/raw.csv, logs, three stacked views. Full native sampling.
Local pages 165..300, initial x 175..235. Input overlay duplicates
two traces on one axis without adding values. See PROBE_MAP.csv.
Require clean solver exit/log, 215 ordered finite columns,
monotone native grid within 1e-5 step, only registered 0.17..0.19 ps gap,
PWL tolerance 1e-9 V and 1e-5 Phi0 per pulse; verify raw and figures.
Use original CT-V5 stable bands (centers +/-1/3 separation for all samples).
Single gates: check initialization, source, ordered JTL B01/B02 and sJTL
BJ1, active CB input and BJ1, no inactive upstream or CB BJ1 winding,
quiet Shift source/input/BJ1. Inactive BJ2 is recorded only.
Check B1 input, stable B1/B2, Carry chain areas, B2 input JJ and late activity.
Phase relative to independently unwrapped median over preceding stable
window. Signed crossings at half-integers. Same-JJ trapezoids using
actual seconds and 2.067833848e-15 Wb, 0.20 turn/area tolerance and
0.03 residual. Record positive and negative contiguous 0.30 mV markers
and all local extrema. Main positive maximum must reach 0.30 mV;
other maxima >=80% separated by a valley below 80% of the smaller
peak are ambiguous. Retain all peak and half-height candidates.
Connected component above half peak with two bracketed edges, linear
edge times for scalar FWHM only. Compare each arm to its matching
single with launch offset removed. No pulse counts from a single metric.
KCL: three CB L4 currents toward T1.I minus T1.L1. Record residual.
CB identity uses BJ1 1->0 minus BJ2 2->3 and subtracts L2/L3/L4
flux increments in netlist directions. Split at valleys on stored grid.
No causal interpretation. All four singles required before dual cases.
Never tune or retry on a physical anomaly. STOP / AWAITING_SCIENTIFIC_REVIEW.
