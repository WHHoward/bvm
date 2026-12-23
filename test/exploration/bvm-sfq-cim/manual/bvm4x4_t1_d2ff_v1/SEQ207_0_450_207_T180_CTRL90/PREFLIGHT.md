This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: SEQ207_0_450_207_T180_CTRL90
base_head: 4f81d177155ed708f48af9f1c81c7917f8fd1b34
physical_review: PENDING

Exploration R3. One authorized continuous transient for this case only.
Reference SEQ207_0_450_207_T200, run 20261222_194643_ulOzKZ, input a2ed3394249a29e1a1d6dbced2ce50fd9d9dadcf.
Freeze the clean input HEAD with V2. Only the source schedule changes.
No sweep, repeat, additional reset, reprogramming or bias restart.
Question reserved for later review: What states and outputs follow one load and the fixed T180_CTRL90 sequence 207, 0, 450, 207?

Keep the parent deck except for the stop time, ten identical sources_work
files and all device and caller parameters. See SOURCE_MANIFEST.json for
closure and tool hashes, CASE_MANIFEST.json for inputs and expected labels.
C2 4x4 BVM, Local1221, Carry557111111, 747 JJ, ten bits each of T1, D2FF
and result DFF. Four shared controls with ten receiver branches each.
Unchanged 12 ohm data loads at OUT_B0..9, SHIFT_SPILL and OVF_OUT.

WRITE_INDEX.csv and stimulus.inc specify one CLEAR and four row writes.
WL/BL from ground to named node, -400 then +400 uA. W R0..R3 = [3, 6, 9, 12],
C0 LSB. Check weights over [350,390) ps. X R0..R3 in order: [10, 6, 9, 5] / [0, 0, 0, 0] / [15, 15, 15, 15] / [10, 6, 9, 5].
S2 has four silent SE slots, S3 selects every row, and S1 and S4 share inputs. Weights include 0 and 1 bits.
Keep every COUNT slot and all controls. Selected SE from ground to row
is +480 uA total (1/5/1 ps). READ and SAMPLE +1.2 mV (1/2/1 ps),
SHIFT and DONE +1.033916924 mV (1/1/1 ps), referenced to ground.
Maintain biases through the end. All times below are source times in ps.
Task starts [400, 1930, 3460, 4990]. COUNT at offsets 0/360/720/1080, READ 180 later,
SHIFT 90 after the first three READs, DONE 90 after final READ,
SAMPLE 90 after DONE. Next task or stop follows SAMPLE by 90.
EVENT_INDEX.csv freezes 52 events and [next event or stop -40, -10)
checkpoints. All states and outputs are theoretical only. Control receptions
expected (READ, SHIFT, DONE, SAMPLE): [160, 120, 40, 40].

.tran 0.01p 6520p 0 0.01p 0
PROBE_MAP.csv freezes the 180 parent signals, units and positive_from to
negative_to directions. All required for drive, storage, quiet branches,
carry, receiver, overflow and outputs. V2 verifies snapshot, hashes, clean
solver log, zero exit, 181 unique ordered finite columns and monotonic
time. First time 0, last within two steps of stop (1e-8 ps tolerance).
Grid residual <=1e-5 step after rounding time to 9 decimal ps. Only the
0.17 to 0.19 ps interval may exceed dt by >1e-8 ps. Verify all 12 drive
currents against PWL at stored times within 1e-12 A. No resampling.
P in rad, no unwrap, phase-area inference, decoding or physical thresholds.
Missing evidence, physical outcomes, convergence and sensitivity UNKNOWN.

PLOT_GROUPS.json: 7 classic dark stacked pages, one signal per row.
Three state groups [0,6520) ps with separate group limits. Remove only
joint bitwise constant plateau interiors, retaining edges and checking
float64 recovery. OUT_B0..9 and SAMPLE_RESULT_B0: keep every point in
[SAMPLE-60,SAMPLE+60) for [1840, 3370, 4900, 6430]. Joint OUT voltage range with 5%
padding. Check markers, limits, values and hashes. Maximum 96 MiB/page.
Retain results/<ID>/raw.csv, frozen inputs, josim.log, run.txt, plots_*/
and private QA and registration. Preserve failures. No new solve to fix
postprocessing. Publish the default gallery. Sync only approved inputs
and the verified V2 index with summary and QA status. No ZIP or Drive.
No scientific interpretation. STOP / AWAITING_SCIENTIFIC_REVIEW.
