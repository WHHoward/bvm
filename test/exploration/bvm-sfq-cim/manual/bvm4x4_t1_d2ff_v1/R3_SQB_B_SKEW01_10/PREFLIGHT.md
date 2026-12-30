This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: R3_SQB_B_SKEW01_10
base_head: ba7dab57ea960c09a8aec3dc1b9588023f121c87
diagnostic_authorization: SCIENTIFIC_REVIEW_AUTHORIZED
physical_review: PENDING

One exploratory transient for the owner's scalable Local and shared-QB pilot, stage B.
Can this loaded skew R3 bit-zero lane represent N=sum(x_i*w_i), including zero
and two? Test exactly the 14 slots and 2 epochs below as ONE solve.
Keep raw, failures and all control windows. No blind sweep, tuning, timestep
ladder, automatic extension, system ranking, route or formal physics approval.
A compares independent, 100 ps ordered and simultaneous reads. B checks
a short stream, bounded offsets, one path, stimulus and IB2 perturbations.
S4 requires a separate evidence decision. No automatic signed integration.

R3 parent SEQ900_540_T200 input f0294fff729986ac61bdd054a1072297f7e42104.
Same model, T200 clocks, 4x4 C2, J1221, carry 557111111, ten T1, D2FF and DFF,
12 ohm OUT, spill and overflow. At SL_R0C0 join both real L_SL outputs directly. Only XBQ_R0C0 remains in this pair. Remove XBQ_R1C0, including its MERGE_1_C0 loading. No isolation assumption.
Original series R_SL=12 ohm and L_SL=0.4 pH remain per branch. No CB before QB.
The R0 QB output goes via L3 to MERGE_0_C0. All sJTL/CB, R2/R3 and other
columns are present. C0 CB3 drives T1.I B0. B0.C traverses five sJTL and
CB_CARRY_B1 to T1.I B1. Check both branches, quiet arms and the loaded result.
744 JJ. Focus QB IB2 240 uA, untouched BQs 240 uA. The nominal source is
02_BQ_0928.cir. Only an explicitly named BQ_TEST changes the focal bias.
SOURCE_MANIFEST.json pins the actual include closure and tools. Probe polarity
is positive_from to negative_to in PROBE_MAP.csv. Phase is raw rad, each
trajectory unwrapped independently. All 1201 columns required and unique.

.tran 0.01p 8800p 0 0.01p 0
Write as in WRITE_INDEX.csv, source 0 to line -400 uA clear then +400 uA row
writes, 1/9/1 ps, C0 only where selected, others clear. Startup 400 ps.
Rewrites if present reserve 900 ps in continuous time. SE total 480 uA
0 to row 1/5/1 ps. Nominal window starts mark reserved slots, even if idle.
READ at +200 ps, DONE and SAMPLE at +100 and +200 ps relative to READ,
release at +300. READ/SAMPLE 1.2 mV 1/2/1, DONE 1.033916924 mV 1/1/1 ps.
SHIFT off, normal shared clocks and ten real pin loads. T1 1.8 mV.
Each entry below is W, X, expected N, slot start, command A, B,
READ and release in ps. None denotes no SE. Leftmost bit is R0, then R1.
01 11 1 400 400 400 600 900
01 11 1 900 900 900.75 1100 1400
01 11 1 1400 1400.75 1400 1600 1900
01 11 1 1900 1900 1901.5 2100 2400
01 11 1 2400 2401.5 2400 2600 2900
01 11 1 2900 2900 2903.14 3100 3400
01 11 1 3400 3403.14 3400 3600 3900
10 11 1 4800 4800 4800 5000 5300
10 11 1 5300 5300 5300.75 5500 5800
10 11 1 5800 5800.75 5800 6000 6300
10 11 1 6300 6300 6301.5 6500 6800
10 11 1 6800 6801.5 6800 7000 7300
10 11 1 7300 7300 7303.14 7500 7800
10 11 1 7800 7803.14 7800 8000 8300

Use the existing V2 wrapper on this case and its full input commit once.
Require zero exit, clean log, frozen hashes, finite ordered columns, increasing
native seconds, [0,stop] coverage within 2 dt + 1e-8 ps. Round only for grid
identity to 9 ps decimals, max error 1e-5 dt. Gap only [0.17,0.19] ps.
All twelve PWL currents within 1e-12 A. No smoothing, interpolation or filling.
All raw, deck, logs and registered QA under results/RUN_ID and private V2 store.
16 default stacked dark pages. Three complete ten-bit state families, native
changes retained, verify joint constant plateau round-trip and common scale.
Contiguous full-precision input, storage, SL, QB, receiver, carry and output pages
cover startup, writes, every read and tail. Additional registered phase pages
via V2 same-raw redraw in rad/(2*pi). Same role order across controls.

Separate read-only review against original hash before/after, after registration.
Use SQB-20261230-v1 in CASE_MANIFEST.json, native time, half-open windows,
no imputation. State bands from A4 rules plus/minus separation/3 for every
sample of [start-40,start-10), each [end-40,end-10) and inter-read guard.
Compare 16 M2, ten L9/L7/L3 states and ten terminal outputs. Pre/post and
exposure extrema separate. Count response [start,READ), OUT [SAMPLE-60,
SAMPLE+60). Screen complements including writes, reset, tails and idle
separately. Recovery proxies relative to each internal event. No causal timing
from source starts. SE and SL maxima, positive half-height widths and delays
are descriptive. Check sum of signed L_SL minus LIN and CB minus T1.L1
to 0.01 uA, including reverse flow. No independent waveform superposition.

Local strict monotonic metrics via bvmtools.sfq on the same JJ, endpoints,
direction and actual samples. Keep signed segments and multiple-turn flags.
Separately use CT-style ordered forward half-well markers relative to each
pre median. Keep reverse crossings. Confirm signed net phase rad/(2*pi) and
native trapezoidal direct V(JJ) area/Phi0 (2.067833848e-15 Wb), each within
0.20 of marker integer, mutual difference <=0.03, settled phase span <=0.05
turn, no opposite markers. Consecutive markers require distinct downstream
increments. Screen V activity at +/-0.30 mV (OUT 0.50), never count peaks.
Port area tolerance 0.20 Phi0. A marker alone is not a local event, received
SFQ or fluxoid. QB output witness BJ3 (4 to ground) with L3, loaded MERGE,
first sJTL and single/zero controls, checking other drivers at shared nodes.
T1 receipt requires the ordered Local path and input J1, common port area,
L9 word, J11 carry and next J1. Inspect D2, Result and OUT separately.
Startup before a settled reference is diagnostic only. Tail L9 span <=1 uA.
On missing, conflicting or ambiguous evidence flag the layer unresolved.
Reserve PASS for all required evidence. No convergence or Gate from this dt.

Record V and I for all 334 independent sources. For each task [start,release],
the last idle reservation, and the common first 500 ps, integrate supplied
V(node)*I for current 0->node, -V(node)*I for voltage node->0, native
trapezoids with shared endpoint. Truncate the last interval at the actual
last sample, compare equal durations. No gap bridging. Check orientation
by KCL. Separate setup/write, T1 bias, internal bias, control, SE and data.
Report ideal port totals apart from conditional 2.6 mV static budget.
External II, fabrication margins, system integration, silicon energy unknown.
STOP after immutable registration and authorized closeout. Independent
scientific review layer only, no silent model change or baseline upgrade.
