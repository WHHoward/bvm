This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: CT09_NOCB_JTL_DC_S1_P20
base_head: 7c33b4437da83d263b2cad431189579efd2718dc
diagnostic_authorization: SCIENTIFIC_REVIEW_AUTHORIZED
physical_review: PENDING

One independent JoSIM transient. Reference 4deb87b16938820b8dc8df5683b794878fe44212, CT07 and CT08.
CT09 130 JJ. Eight original includes and all bias ramps unchanged.
All cuts unchanged from CT07. Keep Shift CB and B0 D2, B1/B2
READ circuitry, B1 SUM jtl2 and D2, B1 to B2 six sJTL and CB.
The two active CBs are absent. DC q via L6 and shunt RB3 unchanged internally.
A: dual last sJTL tied at T1.I. B: dual DC q tied there, no active JTL.
C: Data chain only. No Carry source, RCT_C, DC, jtl2 or final Carry sJTL.
Exact removals and net changes in CASE_MANIFEST edits. No new loads.
Theory only {'s': 1, 'Nd': 1, 'Nc': 1, 'data_ps': [180], 'carry_ps': [200], 'preset_ps': [80], 'delta_source_ps': 20, 'count_B1': 1, 'count_B2': 1, 'carry_count': 1, 'read_ps': 'N/A', 'sum_count': 'N/A', 'after_read': 'N/A'}
PWL positive 1.2 mV 1/2/1 ps. Merge identical 0 V endpoints at 4 ps.
Data preset at 80 ps for S1 only. First formal launch 180 ps.
READ, SHIFT, DONE, SAMPLE silent, readout and clear N/A. No reset.
.tran 0.01p 350p 0 0.01p 0
Keep results/<ID>/raw.csv, logs, registered evidence, stacked full page
and two native windows [165,300), collision viewport [170,280].
No sampling or smoothing. Source closure, event windows, endpoints and
units in SOURCE_MANIFEST.json, EVENT_INDEX.csv, PROBE_MAP.csv.
Require clean solver exit/log, 296 finite ordered columns, native
monotone coverage, step residual <=1e-5, only gap [0.17,0.19] ps,
PWL tolerance 1e-9 V, plot roundtrip and raw hash verification.
CT-V5 fixed engineering screens only. No causal or physical acceptance.
Use half-open windows in ps: bias check 50..75, preset 75..150,
initial 150..165, COUNT and recovery 165..300, integral 165..330,
final 300..340. Keep the raw tail to 350. No extrapolation or retiming.
L9: empty 20.274, full 191.4931 uA, half-width separation/3.
Every sample must stay in one band. Outside or changing: UNKNOWN.
Check B1/B2, D2 and Result initial bands per CT-V1 and static branch
currents, JJ phase and quiet voltages. Voltage activity is marked at
+/-0.30 mV, first extremum per contiguous region, no interpolation.
A/C use independent sJTL BJ1 and L2. B uses B03 and L6. Time references
are directed half-integer crossings from an independently unwrapped
pre-window median on each JJ, first sample in new band. Compare paired
same-device signed trapezoids on native seconds (Phi0=2.067833848e-15).
Net turns and area tolerance 0.20, residual <=0.03. Require ordered
stage evidence; ambiguous/reversing or incomplete timing is UNKNOWN.
Do not count peaks, area or crossings as received SFQ events.
Singles require source, stable initial and final states, driven chain,
no extra winding in the inactive driver or Shift BJ1, B1 input evidence,
B1 Carry and B2 reception consistent with expected. Transient analog
responses alone are not extra winding. Retain non-quiet tails for review.
Shift clarification: use source, actual input and BJ1 only. Retain BJ2
as an observation; it is not a veto. Inactive launch chain still gates.
Explicit continuation: Owner authorized these sixteen held A/B dual-input cases once each to study feedback. No change to the original single-launch HOLD or to circuit parameters. Require one
forward half-turn crossing per intended single on B03, JTL stages if
present, and B1 B_J1 in order. Check Carry with B_J11, first sJTL,
each link signed area and loaded B2 B_J1 plus B2 L9. All downstream
D2 and Result windows must remain identifiable as empty. Input, control,
and output quiet references <0.30 mV absolute at initialization.
After 300 ps flag any non-bias voltage activity >=0.30 mV magnitude
or storage leaving the final band. Inactive branch: check each stage's
signed net area, phase, reverse and forward crossings, not shared q. Doubles never
gate other cases. Missing required measurements remain UNKNOWN.
No repeat, parameter change or follow-up. Physical review PENDING.
