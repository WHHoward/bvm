This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: A1_T1_REDUCER_11B
base_head: b5cf80327eb4bb299e64d516c5b33df5c679bb0e
physical_review: PENDING

Exploration A1. One authorized continuous JoSIM transient. No BVM, D2FF,
shift, auxiliary reset, scan, replay or inter-group bias restart. No extra
solve for postprocessing. User requested stacked figures and authorized
one case-specific V2 profile, direct push of inputs and index, and a single
digest-bound Bridge grant only after registration and publication.
Question for later review: do two time-separated 10-bit DFF words reach
the 11-bit T1 chain and leave the three banks empty after destructive READ?
No state or SFQ inference by the executor. Scientific review not authorized.
Inputs reference test/exploration/bvm-sfq-cim/manual/bvm4x4_t1_d2ff_v1/SEQ207_0_450_207_T180_CTRL90, commit 5f6f3e437f52c4b6e0df11201b2ba15dc6624007.
Seven byte-identical cell/model files. Exact parameters and tool hashes in
sources_work, deck.cir, SOURCE_MANIFEST.json and CASE_MANIFEST.json.

A1 has 666 JJ including receivers. For each of A and B, ten individual
data inputs feed ten THmitll_DFF.a pins. A shared clock per bank and a
separate shared READ each have independent receiver branches per bit.
All 51 source-to-pin paths use +1.2 mV to ground, 1/2/1 ps, series 2 ohm,
dcsfq2 then jtl2. Silent data bits keep the same receiver and load.
DFF.q -> jtl2 -> A_Bi or B_Bi -> its own CB -> T1.I of equal weight.
B0 has 2 CB outputs, B1..9 have 3. Each carry C0..9 uses [5, 5, 7, 1, 1, 1, 1, 1, 1, 1]
sJTL stages by destination B1..10 then its own CB. B10 has carry only.
No intermediate shunt loads. Each T1.S drives one jtl2 and 12 ohm to ground.
C10 drives two jtl2 stages and a distinct 12 ohm OVF_OUT. T1 bias:
three +1.8 mV sources per bit ramp from zero in 10 ps and hold until stop.

.tran 0.01p 7600p 0 0.01p 0
One startup. Source times in ps, never interpreted as pin arrival times.
Parallel LOAD_AB at [400, 2200, 4000, 5800], SAMPLE_A +500, SAMPLE_B +900, READ +1300,
next LOAD_AB or stop +1800. WRITE_INDEX.csv lists all selected data bits.
EVENT_INDEX.csv action is authoritative. For classic plot labels COUNT
means DFF input load only, SAMPLE is qualified by bank, READ is destructive.
Initial quiet check [350,390) ps, then [next source or stop -40, -10) ps.
Expected only: 207+900=1107, 900+900=1800, 511+513=1024, 900+0=900.
Long carry reference C0 through C9 in group 3. Zero B in group 4 still
receives all ten SAMPLE_B clocks. No forced clearing or assumed observation.
Later review covers stored words, transfers, carry chain, quiet branches,
output bits, overflow, extra or missing pulses and natural return to empty.

PROBE_MAP.csv specifies units, direction and role. All probes required.
Stored grid only. Check executable, libraries, links, node fan-in, ports,
JJ expansion, timing, hashes, snapshots, 16 event windows, exit 0, clean
log, 234 unique ordered columns including time, finite and increasing,
first time 0, last within 2 steps of stop (1e-8 ps tolerance). Maximum
grid residual 1e-5 step after rounding to 9 decimal ps. Only [0.17,0.19]
ps gap allowed. Check all 56 ideal PWL nodes at native times within 1e-9 V
(printed scientific precision). No resampling or phase/integration metrics.
PLOT_GROUPS.json fixes three full-run stacked current views, exact joint
plateau interior removal with bitwise round trip, and twelve unthinned
group windows for inputs, carries and outputs. Common y limits within
each family from all registered windows, 5% padding. Verify timestamps,
values, source markers, units, hashes and 96 MiB per page limit.
Keep results/<ID>/raw.csv, frozen deck and sources, run.txt, josim.log,
probe_manifest.csv, plots_*/ and private QA/registration. No ZIP/Drive.
Missing evidence, physics, convergence and sensitivity remain UNKNOWN.
STOP / AWAITING_SCIENTIFIC_REVIEW.
