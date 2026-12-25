This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: CT18_TRIPLE_PWL_CB_D3_S1_C20000_X40000FS
base_head: ebdd22e98d31d538ed94291f4d03c2def76ab4df
diagnostic_authorization: SCIENTIFIC_REVIEW_AUTHORIZED
physical_review: PENDING

One independent .tran 0.01p 350p 0 0.01p 0. CT17 CT17_DUAL_PWL_CB_MINIMAL_D2_S0_T0000FS/20261225_005637_CavKs4 at 3767f2c412a90f3c5617a1392735c20251ec0ee7.
CT17 plus third PWL branch. Voltage-zero X retains all biased stages. No Shift path. Three unchanged 12 ohm loads. Same models, 26 JJ, independent 1.033916924 mV 1/1/1 ps PWL.
Theory only {'s': 1, 'preset_ps': [80], 'offsets_fs': (0, 20000, 40000), 'formal_inputs': 3, 'count_B1': 0, 'carry_count': 2, 'count_B2': 'N/A', 'read_ps': 'N/A', 'sum_count': 'N/A', 'after_read': 'N/A', 'data_ps': [180.0], 'carry_ps': [200.0], 'extra_ps': [220.0]}. No READ, reset or parameter adjustment.
Keep raw, logs and three stacked pages. Full 0..350, local 165..350 ps.
149 ordered finite columns, monotone native grid, only gap 0.17..0.19 ps,
grid residual <=1e-5 step, source errors <=1e-9 V, source area tolerance 1e-5 Phi0.
Half-open ps windows: bias 50..75, preset 75..150, initial 150..165,
COUNT 165..300, integration 165..330, final 300..340, tail 340..350.
Data, Carry and Extra activity and silence controls in the six single-input cases.
Use stored time, signed trapezoids, Phi0=2.067833848e-15 Wb, 0.30 mV markers.
Unwrap raw radians independently, use median initial phase and signed half-integer
crossings. Compare each JJ to its own voltage area, tolerance 0.20 vs reference,
residual <=0.03 turn. L9 bands 20.274/191.4931 uA +/- separation/3 throughout.
Compare B_J1 and B_J11, common and Carry areas, V/12 and KCL. Keep all anomalies.
Last state entry and last Carry markers are distinct. Mark late activity.
No automatic retry or physical acceptance. AWAITING_SCIENTIFIC_REVIEW.
