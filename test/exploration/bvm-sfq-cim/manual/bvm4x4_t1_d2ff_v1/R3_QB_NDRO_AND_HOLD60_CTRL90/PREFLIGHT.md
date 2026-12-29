This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: R3_QB_NDRO_AND_HOLD60_CTRL90
base_head: 80d5359273c335cfbf3b606d6efc1565269b4d94
physical_review: PENDING

Exploratory one-shot experiment, selected independently by the software
comparison of a C2-fed digital working page under the owner's explicit
authorization for a small number of deciding circuit experiments.
A 60 ps page read and a 120 ps page read have different service outcomes
in the fixed scheduling model. Capture the R3 4x4 R0C0 tap under a real
receiver, clocked mask and loaded downstream path. One bounded continuous
condition with four fixed epochs. No tuning, no earlier scientific
assessment, automatic adaptation, convergence claim, sweep or next solve.

Parent SEQ207_0_450_207_T180_CTRL90 / 20261223_101240_GD5HEP / input
5f6f3e437f52c4b6e0df11201b2ba15dc6624007. Retain all original R3 C2 4x4
and QB devices, original Local1221, 557111111 carry, ten T1, D2FF and
Result bits, 12 ohm OUT and spill loads. Change one internal tap only:
QB R0C0 -> jtl2 -> NDRO.a -> NDRO.q -> jtl2 -> AND2.a -> AND2.q ->
jtl2 -> original MERGE_0_C0. The only data source for NDRO.a is the
loaded QB. Other fifteen QB paths are unchanged. New logic uses the
repository ColdFlux THmitll_NDRO and THmitll_AND2 (11 and 15 junctions),
three additional two-junction jtl2 links, 747+32=779 total. Standard
jjmit model is unchanged. See SOURCE_MANIFEST.json and PROBE_MAP.csv.

Twelve WL/BL/SE array PWLs and four shared original voltage controls.
For this new receiver, four additional voltage controls drive reset,
read, mask and AND clock through 3 ohm and 0.5 pH each. Reference fixtures
test/standard/test_ndro.cir and test/standard/test_and2.cir, Git blobs
f9ba4cd1b79661707fc1f0a1ec4e7021461e7a5e and
6973bd428b71185806474f98695b6402a4bc203e. Voltage command from node to
ground +1.5 mV, 1/2/1 ps. These are stimulus conditions only. Record
the actual receiver pin waveforms and internal raw phases. Missing
probe pairs preclude any corresponding claim, including successful
sense, clock retention or transfer. No assumption that a phase turn is
a delivered pulse. Top-level command ports are not a supply integral.

Original clear and mixed W=[3,6,9,12], WL/BL from 0 to line at -400/+400
uA 1/9/1 ps. W checkpoint [350,390) ps, no reprogramming. SE only R0
at 400 and 3100 ps, +480 uA 1/5/1 ps. Its C1 contribution remains 2 on
both strobes. Reset the added NDRO at 310 and 2200 ps. At each of four
source reads issue mask B when enabled at +10 ps, AND CLK at +35 ps.
Four intended masks, loaded NDRO states and nominal T1 word labels:
  E1 read 580/640/700/760,     1111, set 1,       2+4=6
  E2 read 1480/1540/1600/1660, 1010, no reload,   0+2=2
  E3 read 2380/2440/2500/2560, 1111, reset to 0,  0+0=0
  E4 read 3280/3400/3520/3640, 1111, set 1 again, 2+4=6
These are sums of masked reads, not four native MAC jobs. CLOCK, mask
and SET/RESET command times appear in CASE_MANIFEST.json. STATE/OUT
windows and labels are source references only. One T1 READ per epoch
270 ps after the last source read, then DONE 90 ps later and SAMPLE
after a further 90 ps. Original READ/SAMPLE +1.2 mV 1/2/1 ps and DONE
+1.033916924 mV 1/1/1 ps, SHIFT held at 0. SAMPLE starts at 1210,
2110, 3010 and 4090 ps. A 90 ps final guard follows each. The 16 outer
events use [end-40,end-10) ps checkpoints. No automatic interpretation.

.tran 0.01p 4180p 0 0.01p 0
Require frozen input, solver and plotter identities, zero exit, clean log,
coverage from zero to within 2 dt of stop with 1e-8 ps tolerance,
monotone times on grid to 1e-5 dt after rounding ps to 9 decimals.
Only [0.17,0.19] ps may exceed dt+1e-8 ps. Raw columns are exactly
the ordered focus set in PROBE_MAP.csv, unique and finite. V2 verifies
all twelve array current commands to 1e-12 A. Logic voltage stimuli are
hash-frozen; only array currents are in the automatic drive comparison.
Preserve raw phase in radians. Inspect no physical evidence automatically.

Eleven default classic dark stacked pages, one row
per signal. Three full T1/D2FF/Result state pages with lossless plateau
compression. Four OUT pages [SAMPLE-60,SAMPLE+60), four OUT and internal
receiver pages spanning each clock train as listed in PLOT_GROUPS.json.
Within each voltage family keep all stored points, common scale plus
5 percent, and verify raw point equality and axes. 96 MiB/page bound.
Retain raw, solver log, manifest closure, registered run, QA and gallery
on the lab host. Share only reviewed input and index commits to GitHub.
The limited tap omits the large working page, bank selectors and control
distribution. No timing clearance, power, accuracy or system conclusion.
STOP / AWAITING_SCIENTIFIC_REVIEW.
