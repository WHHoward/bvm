This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: R3_DR31_II300
base_head: 4d2be130c7115aa8471a6ce152c9b238ac8bd342
diagnostic_authorization: SCIENTIFIC_REVIEW_AUTHORIZED
physical_review: PENDING

DR31 NORMAL exploration. The 2026-12-31 follow-up user task explicitly authorizes
scientific review under sections I, III and XVII. Two schedules only.
Four runs exactly. No hardware, load, model, JTL or threshold changes.
No internal JTL, bias or device search. No fine grid. Maximum 48 solves.
Plan SHA256 a6b62249d76f9dd3bc04bcb7dff23afed4ffe3a4f019655ee096889a0e5ea20f.
Exactly one JoSIM transient. Preserve failures. Do not repeat for QA.
External timing study II300 at 300 ps. No physical changes. R3_DR31_NOM deck fixed except .tran stop, exact cell closure and loaded R7. COUNT to READ 150, READ to A OUT 65, A to B 70, B to R_READ 170, R_READ to next A 60 ps. Local T1 next COUNT after 150 ps in ordinary steady operation. R7 occupied until R_READ+60 ps. Bank held through OUT+90 ps. Grants at OUT-5 are prearranged reservations, no injection before release.
Reduced stream protocol: 12 planes only if streaming. 64-plane qualification NOT_TESTED. Continuous stream False. Order ['MAX', 'ZERO', 'MIX1140', 'MIX604', 'C31_1', 'C31_1X', 'C31_33', 'C31_33X', 'C60_4']. Directed only: C31_1 and reversed use late B and late A +50 ps. MIX1140 delays first A to READ+540 ps with next COUNT after 90 ps, holds both T1s, then delays second R_READ by 450 ps while the next bank waits. Reservations never inferred from data. Fixed weight version within each transaction; continuous cases have one programming epoch and no drains between owners.
Keep all previous DR31-V1 native checks. Numerical validity, full stable-window and 64-plane qualification separate. Reject point as nominal if any mandatory guard fails. No post-hoc relabel. Review code SHA256 3ed6f6f62bd8762adcb4d5dfff9dd18b6fab38e75fb6a08f35176bd7994b7f8b.
One 4x4 C2 array per side in AB, 16 independent BQ, Local1221,
carry 5/5/7/1/1, six T1 and six DFF per side. No feedback, no Result.
Receiver bits 7 (zero means standalone). Two-sided cases share
one physical T1 chain, data CB per low input, upper bits carry only.
12 ohm terminal after jtl2. All clocks explicit. COUNT 480 uA 1/5/1,
CLEAR and row write -400/+400 uA 1/9/1 ground to line. T1 rails 1.8 mV.
READ, R_READ and DFF OUT 1.2 mV 1/2/1 ps via 2 ohm DC/SFQ and jtl2.
D2 OUT 1.033916924 mV 1/1/1 via jtl2. D2 SHIFT silent and terminated.
.tran 0.01p 17220p 0 0.01p 0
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
