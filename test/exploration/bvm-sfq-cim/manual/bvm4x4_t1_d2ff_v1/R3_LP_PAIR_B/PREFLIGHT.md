This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: R3_LP_PAIR_B
base_head: e3bd0f4230e2c1e2d12f8f8158e088d02f85ac34
diagnostic_authorization: SCIENTIFIC_REVIEW_AUTHORIZED
physical_review: PENDING

Exploration LP1 PAIR_B. Exactly one continuous transient. Six T1 and one bank of six full D2FF. Carry sJTL 5/5/7/1/1.
No Result DFF, SAMPLE, SHIFT feedback link or SHIFT CB. Retain silent
CLK_SHIFT JTL. Six separate Q_SHIFT -> jtl2 -> 12 ohm monitor loads,
bits 0..3 on OUT_B6..9 (R3 gallery monitor channels, NOT payload),
bits 4..5 on SPILL_B4..5. C5 goes to original two-stage OVF termination.
Each Q_OUT drives one jtl2 and a 12 ohm terminal OUT_B0..5. No extra register.
res_result_state shows receiver voltage only. DONE means OUT. Testbench
controls tags. Additional capture markers are first positive 0.30 mV
activity at A_D2 and last T1.C activity >=0.24 mV before READ. These are
timing screens, not stored-state release or counts. Verify JTL_SUM,
JTL_SPILL, carry stages and T1 with direct signed P/V and order.

Two independent electrical fixtures on a common absolute stimulus timeline.
One leg per V2 run. PAIR_A covers k0..3, PAIR_B k4..7. Same owner and plane.
A has CLEAR_ZERO, B has CARRY_32. No electrical summing junction or R11.
B COUNT/READ 60 ps late. A/B command gaps 180/135/120/90 then reversed.
Grant OUT only after old data accepted and hold is complete. Check by
matched tag, absolute sample and port. Reduction only in separate software.
433 JJ. 4x4 C2 R3 Local1221, C0 LSB, independent QB per cell.
Reference SEQ900_540_T180_CTRL90 at a253b6dad7a40e4367b5f8f9d66407b6b2cb0140.
Exact includes, model and tool identities in SOURCE_MANIFEST.json. No device tuning.
Deck fixes ports, load (12 ohm terminals), 1.8 mV T1 rails. .tran 0.01p 4660p 0 0.01p 0
WRITE_INDEX.csv and stimulus.inc freeze every clear/write (ground to line,
-400/+400 uA 1/9/1 ps), selected SE +480 uA 1/5/1 ps. READ/SAMPLE +1.2 mV
1/2/1 ps where present, DONE/SHIFT +1.033916924 mV 1/1/1 ps where active.
EVENT_INDEX.csv source times and half-open checkpoints, CASE_MANIFEST.json
transactions, q and cumulative references. Testbench owns valid/pending,
grant, version, owner and plane. No inferred zero release. Only p0 retires.
PROBE_MAP.csv ordered focus set, positive_from to negative_to, phase radians.
All required. Preserve results/RUN_ID/raw.csv, actual deck, logs and plots.
V2 freeze, zero exit, clean log, unique finite columns, actual increasing
seconds 0 through stop within 2 dt +1e-8 ps, grid to 1e-5 step after 9
decimal ps rounding, only [0.17,0.19] ps gap, 12 drives within 1e-12 A.
Classic stacked dark, state plateau bitwise lossless, axes and hashes checked.
Do not alter raw or repeat. Register, publish, verify and sync inputs/index.

Separate LP1 review after registration. No solver, parameter, deck, timing or
raw changes by review. Match SHA before/after. For every plane use the 30 ps
ending 10 ps before COUNT, READ, DONE/SHIFT, SAMPLE and release, shortened to
[-0.45,-0.12] of prior interval for intervals below 90 ps. Check every sample
against A4 centers +/- 1/3 separation for M2,L9,L7,L3. Hold guards after
80 ps until OUT-10 and from COUNT+150 to READ-10 when positive. State
after READ from next checkpoint, after SHIFT from next COUNT pre. Compare
to integer oracle. Control and port activity screens per a4_rules.json.
Native trapezoids/Phi0 2.067833848e-15 Wb, signed terminal area within 0.10
of bit, positive 0.50 mV screen, negative/idle and overflow separately.
Output [command-5,min(command+70,next output-5)) ps, complement separately.
Direct P,V for same JJ and direction, independent unwrap. Signed net and area
within 0.20 of target, mutual difference <=0.03, settled span <=0.05 turns.
Source/clock to loaded port order by positive 0.30 mV activity (DONE 0.23).
Local event claims require bvmtools.sfq strict segment. No peak counting.
Fixed-grid functional comparison only. No SFQ transport Gate, convergence,
mechanism, untested minima, hardware, system energy or automatic extension.
