This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: A2_DOT8_SEQ1107_990
base_head: c3856b0c2c51370808343de3d28d1564e489494f
physical_review: PENDING

Exploration A2, one authorized JoSIM transient, 2 dot product(s).
The question for later review is whether two concurrent 4x4 Local words
can be read in succession by the 11-bit T1 chain, including full carry
and natural return to empty. All expected values are theory only.
Weights [A,B] by row: [[15, 15, 15, 15], [3, 6, 9, 12]]. Four unsigned bits per row, C0 LSB.
Inputs per transaction [A,B]: [[[15, 15, 15, 15], [10, 6, 9, 5]], [[9, 9, 9, 9], [15, 15, 15, 15]]]. Expected Local words: [[900, 207], [540, 450]].
Final unsigned dot products: [1107, 990]. No extra reset, reprogramming,
bias restart, alternate timing, scan, replay or automatic follow-up.

Frozen inputs: deck.cir, stimulus.inc, unchanged ten-cell/model file
closure in sources_work, WRITE_INDEX.csv, EVENT_INDEX.csv, PROBE_MAP.csv
and PLOT_GROUPS.json. CASE_MANIFEST.json and SOURCE_MANIFEST.json bind
topology, device parameters, reference commits, actual tool and input
digests. Two distinct R3 747 JJ networks, each Local1221 and Carry557111111.
Disjoint ideal control sources per bank with 10 original branches each.
Remove only the 20 intermediate 12 ohm OUT test shunts. Each local
Result DFF.q uses its existing jtl2, driving one A1 CB of its own weight.
No A1 operand DFFs, artificial loaders, duplicate SAMPLE or output buffers.
A1 contribution 286 JJ with Carry5571111111 (24 sJTL), 30 CB, 11 T1,
11 dcsfq2 and 24 jtl2. B10 takes only B9 carry. Full count 1780 JJ.
Independent REDUCE_READ with 11 branches. 12 ohm to ground only on
each local OVF_OUT and SHIFT_SPILL, final OUT_B0..10 and reducer OVF_OUT.

Per Local, CLEAR at 15 ps then row writes at 65/115/165/215 ps.
WL/BL 0 to named node, -400 then +400 uA, 1/9/1 ps. Selected SE
+480 uA total per row, 1/5/1 ps. Both quiet and selected branches stay
connected. All T1 rails ramp to +1.8 mV in 10 ps and hold to stop.
Local READ/SAMPLE and REDUCE_READ +1.2 mV 1/2/1 ps via 2 ohm,
dcsfq2 and jtl2. SHIFT/DONE +1.033916924 mV 1/1/1 ps via jtl2.
Source times are not measured pin arrival times. First COUNT 400 ps,
planes 360 ps apart, READ +180 ps after COUNT, SHIFT +90 ps after
first three READs, DONE +90 ps after last READ. SAMPLE_A at 1840 ps,
SAMPLE_B at 2240 ps, REDUCE_READ at 2640 ps. Period 2640 ps.
Initial window [350,390) ps. For all 30 events, inspect later at
[next source or stop minus 40, same reference minus 10) ps. No thresholds.

.tran 0.01p 5680p 0 0.01p 0
Mechanical QA: frozen runner, source closure, no overwrite, solver exit 0,
clean log, ordered time plus 324 unique probes, units and orientations
per PROBE_MAP.csv. All required. Include 24 current drives for PWL checks,
all 32 weight states, column outputs, Local storage, clock receivers,
count inputs, carry chains, spills, operand interfaces and reduced outputs.
Omit redundant internal transfer and device phase probes. No phase-area,
switching, bit decoding or mechanism claims. Check finite monotone native
grid from 0 to within two steps of stop (1e-8 ps tolerance), grid residual
<=1e-5 step after rounding to 9 decimal ps, only [0.17,0.19] ps gap.
All 24 PWL currents within 1e-12 A. Verify voltage source schedules
statically. No resampling. V2 verifies raw and plot hashes and exact axes.
Classic stacked dark as requested, one trace per row. Three full state
pages, exact joint plateau interior removal only and float64 round trip.
Shared A/B Result limits. Independent reducer storage scale. Joint output
limits across transactions, all samples [REDUCE_READ-60,+160) ps for
eleven OUT and REDUCE_READ_B0. 5% padding per family. 96 MiB/page.

Retain results/<ID>/raw.csv, snapshot, logs and plots, server QA and
registration. Preserve failed attempts. Repair postprocessing on same raw.
No ZIP or Drive. Sync only inputs/config and the verified portable index.
Bridge: one approved digest pin for this run after QA and publication.
Physical outcomes, convergence and sensitivity UNKNOWN. Missing evidence
limits interpretation to UNKNOWN. STOP / AWAITING_SCIENTIFIC_REVIEW.
