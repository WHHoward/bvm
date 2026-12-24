This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: CT14_NOCB_SINGLE_PWL_JTL_D8_S1_T04
base_head: 95b8c00c5ca0bff9793b166a0f40fe967bf5b364
diagnostic_authorization: SCIENTIFIC_REVIEW_AUTHORIZED
physical_review: PENDING

One cold transient per case. CT12 anchor CT12_NOCB_SINGLE_PWL_JTL_D2_S1_T04/20261224_223034_7m6qMb at c85516c58703b5a3d5985eb50d973b364d7fe01a.
CT12: loaded B1 and B2. B2 Carry -> XLB_SJTL_CARRY_B3 -> original 12 ohm cut. No B3 register.
121 JJ. .tran 0.01p 350p 0 0.01p 0. Original eight includes, bias ramps
and quiet READ/SHIFT/DONE/SAMPLE. SUM readout and post-READ clear N/A.
Single component 1.033916924 mV positive 1/1/1 ps. Exact superposition
at sorted union of knots, no peak-count assumption. One component is
2.067833848e-15 Wb, not proof of delivery. Theory: {'s': 1, 'N': 8, 'data_ps': [180.0, 184.0, 188.0, 192.0, 196.0, 200.0, 204.0, 208.0], 'preset_ps': [80], 'source_type': 'SEPARATED_SOURCE', 'delta_source_fs': 4000, 'delta_source_ps': 4.0, 'component_area_phi0': 1, 'count_B1': 1, 'carry_B1': 4, 'count_B2': 0, 'carry_B2': 2, 'read_ps': 'N/A', 'sum_count': 'N/A', 'after_read': 'N/A'}.
PWL source V(CT_D_DRV) vs independent full-grid sum <=1e-9 V.
Formal area tolerance 1e-5 Phi0 per component on total. Never split
overlapping total into individual measurements. Check release of
preset separately. No adjustment to source times or amplitude.
Check ordered finite 251 columns, solver exit/log, monotone
native time, 1e-5 step residual, 0.17..0.19 ps registered gap only.
Snapshot raw, logs and hashes in results/<ID>/ and V2. Three original
stacked views, full 0..350 and local [165,300) ps, per-JJ unwrapped
rad, native resolution. Required probes and directions in PROBE_MAP.csv.
See EVENT_INDEX.csv. Initialization 50..75, preset 75..150, initial
150..165, COUNT 165..300, integrated 165..330, final 300..340, tail
340..350 ps, all half-open. Preserve late activity. Retain every signed
0.30 mV excursion peak (first max per contiguous region). Independent
rad unwrap, relative to prior stable median; record each signed change
of floor(relative turns+0.5), first new-band sample. Compare same JJ
net turns to signed trapezoids on native seconds. CT12 tolerances:
0.20 turn/area to observed crossing multiplicity, 0.03 residual;
timing requires only forward crossings, one voltage marker per crossing
within 2 ps on that same JJ, and matching signed area. Ambiguity: UNKNOWN. Never force correspondence to source N.
L9 centers 20.274/191.4931 uA +/- one third gap over entire window.
Original D2FF/Result bands. No single marker or endpoint is an event count.
Configuration, source or initialization error: retain and stop. Other
independent cases continue through physical anomalies. No extra solve,
extension, scan, convergence or physical classification. PENDING.
