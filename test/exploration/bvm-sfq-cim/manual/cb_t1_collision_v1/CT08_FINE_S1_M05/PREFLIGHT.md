This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: CT08_FINE_S1_M05
base_head: 961f1c959c80757ccdd7d8ffec63c308d4a1f6e9
diagnostic_authorization: SCIENTIFIC_REVIEW_AUTHORIZED
physical_review: PENDING

One independent cold transient, .tran 0.01p 350p 0 0.01p 0.
134 JJ. TS07 B1 fixture, all 184 probes, eight model files, bias ramps
and loads identical to CT05_DC_S1_Z00 / 20261224_181124_cxTgG6 at 65bf7a66c3950ff29ae25ddec08f61afbd519c80.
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
READ is retained electrically with zero stimulus. SHIFT/DONE/SAMPLE quiet.
No SUM readout or post-READ state: N/A. No reset. Theory only: {'s': 1, 'data_ps': [180], 'carry_ps': [175], 'preset_ps': [80], 'read_ps': 'N/A', 'Nd': 1, 'Nc': 1, 'target_interval_ps': -5, 'correction_fs': 0, 'interval_kind': 'C-D', 'count_state': 1, 'count_end_B2_expected': 1, 'carry_count': 1, 'sum_count': 'N/A', 'after_read': 'N/A'}.
Source pulses positive 1.2 mV, 1/2/1 ps. No trigger corrections.
Windows in ps, half-open: {'init': [50, 75], 'preset': [75, 150], 'initial': [150, 165], 'count': [165, 300], 'integral': [165, 330], 'final': [300, 340]}. See EVENT_INDEX, WRITE_INDEX and
PROBE_MAP for control, orientation and units. All drive and state
definitions inherit CT-V1. Check B1, B2, both D2 and Result banks in
each initial window using full-window center +/-1/3 separation bands
and quiet branches below 0.30 mV. P in raw rad. Driver check: signed
area and turns +/-0.20 of expected, same-JJ residual <=0.03 turn.
Peaks: first maximum in each contiguous >=0.30 mV region on actual
CB inputs. Preserve every candidate. Multiple/absent pairs UNKNOWN.
No activity marker or integral alone establishes an SFQ count.
Only CT08 points fixed by the owner after the registered CT07 gate.
Mechanical: clean exit and log, 185 finite ordered columns, native
monotonic grid within 1e-5 step, 0.17..0.19 ps registered gap only,
drive error <=1e-9 V, raw and plot digest checks. Classic stacked pages,
local traces [165,300) ps, no smoothing or decimation. Preserve
results/<ID>/raw.csv and logs. No repeats, retiming, or extra points.
State not evidenced is UNKNOWN. STOP / AWAITING_SCIENTIFIC_REVIEW.
