This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: R3_DR31_STREAM_NOM
base_head: 1630d48f1a4493ad18099bebd8bd070085f6c474
diagnostic_authorization: SCIENTIFIC_REVIEW_AUTHORIZED
physical_review: PENDING

DR31 NORMAL exploration. The revised 2026-12-31 user task explicitly authorizes
scientific review under sections I, III and XVII. R1 supersedes R0.
Only three complete schedules and necessary functional interface repairs.
No internal JTL, bias or device search. No fine grid. Maximum 48 solves.
Plan SHA256 f99d7a8ffb192388cc50904fcd90aa1d5972d8ac0340b8c0e15fc716b218623a.
Exactly one JoSIM transient. Preserve failures. Do not repeat for QA.
R1 NOM at 400 ps. Identical major topology. Ordinary COUNT to READ 180, READ to A OUT 90, A to B 100, B to R_READ 210, R_READ to next A 90 ps. Changes only on separately labeled diagnostic transactions. Real CB data on bits 0..5. Bit6 only via carry. No output bank on R7.
Continuous stream True. Order ['MAX', 'ZERO', 'MIX1140', 'SIG', 'MAX', 'MIX1140', 'ZERO', 'ALT', 'MIX1140', 'MAX', 'SIG', 'ZERO', 'MAX', 'ALT', 'ZERO', 'MIX1140']. When streaming, two context tags may coexist until old R terminal consumed. Bank release 90 ps after OUT (75 minimum for tight), R ownership held through physical delivery and until 90 ps after RR (80 tight). No next injection before release. Same checker DR31-V1. No extrapolation beyond loads and tested synthetic cases.
One 4x4 C2 array per side in AB, 16 independent BQ, Local1221,
carry 5/5/7/1/1, six T1 and six DFF per side. No feedback, no Result.
Receiver bits 7 (zero means standalone). Two-sided cases share
one physical T1 chain, data CB per low input, upper bits carry only.
12 ohm terminal after jtl2. All clocks explicit. COUNT 480 uA 1/5/1,
CLEAR and row write -400/+400 uA 1/9/1 ground to line. T1 rails 1.8 mV.
READ, R_READ and DFF OUT 1.2 mV 1/2/1 ps via 2 ohm DC/SFQ and jtl2.
D2 OUT 1.033916924 mV 1/1/1 via jtl2. D2 SHIFT silent and terminated.
.tran 0.01p 26280p 0 0.01p 0
Exact closure, hashes, planes and protocol in SOURCE_MANIFEST.json,
CASE_MANIFEST.json, WRITE_INDEX.csv, stimulus.inc. COUNT/READ/DONE/SAMPLE
display Local count/read/out and receiver read. Legacy state filenames
denote focused current panels only, as titled. EVENT_INDEX checkpoints
are activity navigation only. Protocol labels and grant from bench.
PROBE_MAP directions from positive to negative. All columns required.
V2 validates clean snapshot, zero exit, clean log, finite unique ordered
columns, monotonic native seconds, 0 to stop within 2 steps, grid 1e-5 step
after rounding to 9 ps decimals, only the registered initial missing sample,
PWL error <=1e-12 A. Stacked dark native plots with exact plateau checks.
Retain results/RUN_ID including raw.csv, deck, controls, logs and pages.
After registration read-only analysis verifies SHA before/after. No raw
mutation, replay or changes by analysis. Phase raw rad per JJ, compare
unwrapped delta/(2pi) and same-signed actual trapezoids / 2.067833848e-15.
No counts from peaks. Use bvmtools.sfq for strict local diagnostics.
Calibrate L3 using medians in [OUT-40,OUT-10) and [OUT+70,OUT+100)
for CAL, require distinct sign-consistent bands for all lanes and separation
>100 uA, freeze midpoint centers of per-label medians +/- separation/3.
Terminals [trigger-5,trigger+85) within 0.10 Phi0 of bit and 0.50 mV
positive screen, separate negative and complement. Same JJ delta and
area within 0.20, disagreement <=0.03. Contract in CASE_MANIFEST.
Energy on [first COUNT,last release) and full stored range by signed
native trapezoids, -V*I on voltage sources, +V*I on current injections.
Missing rails and external overhead unknown. No PVT or system claims.
