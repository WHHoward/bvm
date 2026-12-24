This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: CT17_DUAL_PWL_CB_MINIMAL_D2_S1_T20000FS
base_head: 43c8c9a14bbe90cdec70c9abc8deaae5d4c42b65
diagnostic_authorization: SCIENTIFIC_REVIEW_AUTHORIZED
physical_review: PENDING

One independent .tran 0.01p 350p 0 0.01p 0. 21 JJ.
Reference f41ceb18f40ec56d1c4d9331b5b3a0899c10bd99 / CT15_DUAL_PWL_CB_D2_S1_T20000FS / 20261225_001600_dkOnzy.
Only seven retained instances. CLK, SUM and Carry each terminate into 12 ohms to ground; no equivalence to active loads assumed. No B2, external controls or readout.
Exact retained wiring in deck.cir, removals and cuts in CASE_MANIFEST.json.
Positive 1.033916924 mV 1/1/1 ps PWL. Theory only {'s': 1, 'Nd': 1, 'Nc': 1, 'preset_ps': [80], 'data_ps': [180], 'carry_ps': [200.0], 'delta_source_fs': 20000, 'delta_source_ps': 20.0, 'count_B1': 1, 'count_B2': 'N/A', 'carry_count': 1, 'read_ps': 'N/A', 'sum_count': 'N/A', 'after_read': 'N/A'}.
Bias 50..75, preset 75..150, initial 150..165, COUNT 165..300,
formal integration 165..330, final 300..340, tail 340..350 ps, half-open.
READ absent or silent. Readout and reset N/A. No bias adjustment.
Keep results/<ID>/raw.csv, logs and three stacked native views.
Local [165,300) ps, initial x [175,235]. Verify every value and overlay.
Require clean log/exit, 116 ordered finite columns, monotone native
time, grid residual <=1e-5 step, only gap 0.17..0.19 ps, PWL <=1e-9 V
error, integral within 1e-5 Phi0 per source. Signed trapezoids on actual
seconds, Phi0=2.067833848e-15 Wb. Directions in PROBE_MAP.csv.
Apply CT15 loaded input peak and FWHM rules (0.30 mV markers); retain
all local extrema. Phase: continuous unwrap, stable median zero,
signed half-integer band changes at first native sample. Same device
phase/area +/-0.20 vs reference, residual <=0.03 turn. No event inference
from single features. L9 bands: 20.274/191.4931 uA +/- separation/3,
all window samples. Keep original downstream bands where applicable.
Singles check bias, initialization, active and idle JTLs and CB.BJ1,
not idle BJ2 alone. Require B1 input, stable count, B_J11 and Carry
output evidence. CT16 requires six-link and B2 reception, CT17 instead
requires measured terminal current consistent with V/12 and signed
Carry response. Late non-bias activity >=0.30 mV requires review.
Only four qualifying singles release this topology's doubles.
For t>=165 ps use the same endpoints for direct common voltage integral,
CB winding difference minus 4.5 pH times L4 current change, T1 input
winding plus L1/L2 terms and storage-loop balance. Also check 160 uA
constant bias and delta currents. Independent engineering evidence only.
No repeat, scan, auto-repair or parameter changes. AWAITING_SCIENTIFIC_REVIEW.
