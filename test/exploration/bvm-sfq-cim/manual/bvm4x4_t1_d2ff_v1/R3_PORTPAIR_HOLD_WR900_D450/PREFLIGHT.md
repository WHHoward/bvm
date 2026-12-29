This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: R3_PORTPAIR_HOLD_WR900_D450
base_head: 0ad544284e7472ed200971c23ff48a0e80a2f24e
physical_review: PENDING

Independent software-driven question for the owner's open study. In the
new segmented four-load design, holding weights or rewriting them after
each read leads to different deadline eligibility. Record the minimum
meaningful array precursor with actual shared loads, the one-plane
reference, a row-selective four-plane word and a reference replay, before
and after replacing the weights. Capture all top-level source-port pairs.
One continuous transient with one specified schedule. The choice is
from the new software model alone. No scientific interpretation of earlier
solver results, stimulus adaptation, extrapolation or next solve.

Frozen reference SEQ207_0_450_207_T180_CTRL90, 20261223_101240_GD5HEP,
input 5f6f3e437f52c4b6e0df11201b2ba15dc6624007. Keep all 747 JJ, all
cell parameters, 4x4 C2 and BQ, Local1221, carry 557111111, T1/D2FF/DFF
x10 and the entire network. 12 ohm OUT_B0..9, SHIFT_SPILL and OVF_OUT.
Four shared control lines with ten receivers each. SOURCE_MANIFEST.json
pins the ten subcircuit/model files, runner, solver, libraries and plotter
via the existing workflow. All original 180 probes and 80 new terminal
observations are required. PROBE_MAP.csv records channel, orientation,
units, meaning and status. Missing pairs preclude any port energy claim.

.tran 0.01p 8320p 0 0.01p 0
WRITE_INDEX.csv has two clear-then-row-write epochs using 0 to WL/BL
-400 then +400 uA with 1/9/1 ps pulses. Initial weights [3,6,9,12],
first state checkpoint [350,390) ps. At 3910 ps reserve 900 ps, clear
at 3925 ps and write [8,1,4,2] on the same lines. New checkpoint
[4760,4800) ps. No restart, clearing computational state or rebiasing.
Both epochs use [1,1,1,1] one plane then [15,0,0,0] four planes then
[1,1,1,1] one plane. C0 is LSB. Theoretical unsigned outputs only
[30,45,30,15,120,15]. The distinguishing row has different bits. A
reference sum alone cannot establish retention at each cell.
Start times [940,1480,3370,4810,5350,7240] ps. For each MSB-first plane
issue 0 to SE +480 uA 1/5/1 ps on selected rows, READ after 270 ps and
SHIFT (last plane DONE) after 90 more. Next plane or SAMPLE after 90.
READ/SAMPLE +1.2 mV 1/2/1 ps, SHIFT/DONE +1.033916924 mV 1/1/1 ps.
SAMPLE at [1390,3280,3820,5260,7150,7690] ps plus 90 ps guard. 42 events,
expected READ/SHIFT/DONE/SAMPLE counts [120,60,60,60] across ten bits.
Each checkpoint is [event end-40,event end-10) ps. Source clocks at rest
outside commands, bias remains on. No integration, phase inference,
logic extraction or hardware judgement is authorized here.

Predeclared for later review only. On original SI time points, orient
top-level current sources 0 to node, supplied power V(node)*I(source).
For top-level voltage sources node to 0 use -V(node)*I(source) subject
to independent JoSIM sign verification. Preserve raw radians. Use the
trapezoid rule on half-open intervals with shared boundary samples,
no imputation over gaps. Compare equal-length idle [400,940) and
[7780,8320) to [940,1480), [3370,3910), [4810,5350) and [7240,7780).
Report the 900 ps rewrite [3910,4810) and 1890 ps dense-row windows
separately. Keep bias, controls and WL/BL/SE separate. Excludes all
unmetered internal supplies. No aggregate chip power, 12-column sign
operation, timing margin, or SFQ reception is proved.

V2 mechanical QA requires zero solve exit, frozen hashes, all 261 columns
finite and ordered, native time monotone from zero to within 2 dt of
stop plus 1e-8 ps, grid error <=1e-5 dt after rounding ps to 9 decimals.
Only [0.17,0.19] ps is an allowed step gap over dt+1e-8 ps. All 12
current-source PWLs checked to 1e-12 A. Nine default stacked figures,
classic locked, dark, one signal per row. Three full-state families
[0,8320) separately scaled, preserve joint plateaus and verify roundtrip.
Six OUT+SAMPLE narrow pages [sample-60,sample+60) with native points
and joint voltage scale plus 5 percent. Voltage and current pairs are
raw-only. Check plot order, ranges, hashes and values. 96 MiB/page bound.
Preserve raw.csv, frozen inputs, logs, plots, QA, registration and gallery
on server. Only reviewed input and index commits go to GitHub. Retain any
failure and do not repeat a solve. STOP / AWAITING_SCIENTIFIC_REVIEW.
