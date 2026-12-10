# C2 4×4 shared WL/BL and row SE

This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL. Exploration, four authorized solves, one fresh attempt per condition. Baseline and source digests are in experiment.yaml. Repository and local run inventory at the base commit contain no matching shared-write 4×4 deck. The 2×4 family supplies the wiring and JoSIM output conventions. Four branches load each shared line. ±400 µA are source totals. Each SL drives its own frozen QB and 2 Ω load.

Before solving, run check_inputs.py and the platform run.sh --check for all four registered run IDs. The separate checker verifies the prepared topology, probe units/directions, event order, all intermediate bitmaps, exact source PWL knots and zero intervals. Observe initialization pre-window as recorded. Known issue from prior human review: JS1/JS2 showed two or three slips depending on row weights. Deferred for independent review. Representative-cell internals are recorded at R0C0 only.

Use stored samples and half-open windows. Descriptive quantities, including phase span, are defined in scripts/shared_write_metrics.py. Capture every stored row and preserve any anomalies for manual review. The user requests four lossless individual archives with run-local input and QA records, a small batch index and no large HTML. End after these four cases.
