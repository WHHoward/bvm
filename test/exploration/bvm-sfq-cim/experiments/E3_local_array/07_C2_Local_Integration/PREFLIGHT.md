# C2 Local 4×4

This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL. Four A01 solves only. Baseline and sequence in experiment.yaml. The shared row WL, column BL and row SE sources retain their physical four-way loads. Private SL to QB, four 1211 chains and four column loads. Controls are U0, the DIAG map and idle input windows. Output is four analog traces. Arrays use R0→R3 input order and C0→C3 bit weights 1,2,4,8. Compare the actual source knots, full hierarchy and registered expected maps/counts before solving.

Measure raw samples in [t,t+100) ps, storage means in [t−15,t−5) and [t+40,t+80). Use signed, positive and negative voltage areas and contiguous polarity excursions above ±10 µV as activity markers. Describe each excursion separately, flag boundary activity, opposing polarity and segmentation ambiguity. Report SFQ counts as pending review. Phase displacement and span use radians/(2π); the series CB BJ2 alone does not count outputs. No time shifts or smoothing. Prior JS1/JS2 two/three-slip difference remains deferred. No follow-up solve. Deliver four overviews, two C0 diagnostics, one storage view and an offline index.
