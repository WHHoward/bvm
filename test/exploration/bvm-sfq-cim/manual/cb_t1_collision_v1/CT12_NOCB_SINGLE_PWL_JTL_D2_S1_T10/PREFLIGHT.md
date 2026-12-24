This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: CT12_NOCB_SINGLE_PWL_JTL_D2_S1_T10
base_head: ed606581969943c0825685e76f65292a3dfa248f
diagnostic_authorization: SCIENTIFIC_REVIEW_AUTHORIZED
physical_review: PENDING

One independent cold start. Reference 6aea8966abe3bc4542ea64376ac21478819de8c3, CT11_NOCB_SINGLE_JTL_D1_S1/20261224_212714_noHEjd.
CT11 cuts, remote shunts, quiet SHIFT CB and B0 receiver, B1 SUM,
six-stage Carry and loaded B2 retained. Four READ/SAMPLE DC/SFQ
converters still present, all controls silent. Remove RCT_D and
XCT_DC_D only. V_D drives CT_D_DRV, not the common T1.I node.
121 JJ. .tran 0.01p 350p 0 0.01p 0. Eight unchanged cell/model includes.
Bias ramps retained through stop. Positive 1.033916924 mV, 1/1/1 ps
PWL. Applied nominal area 2.067833848e-15 Wb per pulse. No readout
or reset. Theoretical only: {'s': 1, 'preset_ps': [80], 'data_ps': [180, 190], 'N': 2, 'delta_source_ps': 10, 'count_B1': 1, 'count_B2': 1, 'carry_count': 1, 'read_ps': 'N/A', 'sum_count': 'N/A', 'after_read': 'N/A'}. Quiet controls and no-preset S0
are controls. Keep results/<ID>/raw.csv, logs and classic stacked
pages full 0..350, local 165..300 ps, collision viewport 175..250 ps.
Preserve all samples, high precision, raw rad and signed current directions.
Mechanical: exact inputs and loads, clean log, zero exit, 224
finite ordered columns, monotone grid residual <=1e-5 step, known
0.17..0.19 ps gap only, voltage PWL error <=1e-9 V, roundtrip, raw hash.
See PROBE_MAP.csv for endpoints and SOURCE_MANIFEST.json for hashes.
Half-open ps: bias 50..75, preset 75..150, initial 150..165,
COUNT 165..300, integration 165..330, final 300..340, tail 340..350.
L9 reference 20.274/191.4931 uA +/- separation/3 for every sample.
D2 and Result use CT-V5 bands. Out of band is UNKNOWN, no recalibration.
Use CT-V5 first signed extrema in contiguous +/-0.30 mV regions.
Measure V_D trapezoids on actual seconds incl. zero endpoints t..t+3,
per-pulse area tolerance 1e-5 Phi0. Positive half-integer phase crossings
relative to independently unwrapped baseline median use first new-band
sample. Require intended forward sequence and no reverse crossings,
same-JJ V integral and net turns within 0.20 of expected and residual
<=0.03. Ambiguous intervals UNKNOWN. No single feature proves SFQ count.
Gate on bias and initial states, source and ordered B01/B02/BJ1/B_J1,
B1/B2 final bands and B_J11 / six Carry links / B2 input evidence.
Check inactive controls, Shift input and BJ1, not Shift BJ2 alone.
Require stable final bands and no sustained activity to end. Only both
singles can release the ten doubles. No retry, optimization or extra runs.
No minimum interval, convergence or causality claim. STOP pending review.
