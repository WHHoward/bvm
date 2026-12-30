This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: R3_LP_A1
base_head: 9d9a91010ca539423d0f7c42761dd14c073cda14
diagnostic_authorization: SCIENTIFIC_REVIEW_AUTHORIZED
physical_review: PENDING

Exploration LP1 A1. Exactly one continuous transient. Original R3 747 JJ, full ten T1, ten D2FF, ten Result DFF. SHIFT drive silent. Four DONE/SAMPLE pairs per dot.
747 JJ. 4x4 C2 R3 Local1221, C0 LSB, independent QB per cell.
Reference SEQ900_540_T180_CTRL90 at a253b6dad7a40e4367b5f8f9d66407b6b2cb0140.
Exact includes, model and tool identities in SOURCE_MANIFEST.json. No device tuning.
Deck fixes ports, load (12 ohm terminals), 1.8 mV T1 rails. .tran 0.01p 10470p 0 0.01p 0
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
