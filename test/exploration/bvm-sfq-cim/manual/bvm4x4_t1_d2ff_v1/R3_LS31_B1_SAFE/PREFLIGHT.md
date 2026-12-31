This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: R3_LS31_B1_SAFE
base_head: 5abbdeeee409392821a8cff99731c6c53802c56b
diagnostic_authorization: SCIENTIFIC_REVIEW_AUTHORIZED
physical_review: PENDING

LS31 B1 SAFE. One authorized transient under the owner's explicit
scope for direct Local scale and batching, staged review, limited corrections
and conservative, nominal, tighter points. No tuning by signature, no
network or model change. 8 rows, 32 C2 BVM and distinct BQ,
four fixed columns, 4-row tiles, serial 1/2/2/1 sJTL+CB per column.
Two original 4-row tiles. Each last column CB feeds common T1.I. One 7-bit chain, 7 DFF. No reducer or feedback. Low four inputs shared, higher bits carry
only, sJTL counts 5/5/7 then one per remaining link, each with carry CB.
7 T1, jtl2 SUM, 7 DFF, jtl2 OUT, 12 ohms. No intermediate
read, reset, bank, feedback or reducer. OVF two jtl2, 12 ohm.
628 JJ from DR31_NOM 6d387b0c6c6a8183c78ce57380f7960f637ba0b0 includes.
Real independent WL/BL ground to pin -400/+400 uA 1/9/1 ps, selected
SE +480 uA 1/5/1 ps, T1 1.8 mV, shared READ and OUT 1.2 mV 1/2/1
via 2 ohm, dcsfq2 and jtl2. Each launch covers 8 rows with
80 ps fixed internal tile offset, separate batch starts when applicable.
Source offsets in CASE_MANIFEST.json. Same hardware for all modes of a size.
Times ps from zero. .tran 0.01p 12740p 0 0.01p 0
Exact events, versions, valid even when zero, sampled planes and clocks
in EVENT_INDEX, WRITE_INDEX, stimulus.inc and CASE_MANIFEST. COUNT markers
denote physical tile reservations; DONE is OUT. Source-event checkpoints
are navigation only. Grant at OUT-5, release at OUT+90. READ after release.
Testbench controls, no physical tags. PROBE_MAP defines all required
directions and units. Legacy gallery state filenames refer to real
T1 and DFF focus groups only, no D2FF or second Result. V2 stacked dark
native values, exact plateau roundtrip, ordered finite columns, PWL within
1e-12 A, monotone 0.01 ps grid to 1e-5 step, sole gap 0.17 to 0.19 ps,
stop within 2 dt+1e-8 ps, clean log and hashes required.
Preserve results/RUN_ID/raw.csv, deck, plot pages, logs, failures and
registration. Separate read-only review with before/after hash, no
mutation, rerun, resampling or smoothing. Full LS31-V1 contract, source
closure and plan pinned. Numerical, margin and diagnostic flags separate.
No global minimum, PVT, energy ranking or hardware acceptance.
Plan SHA256 dd6fa529eff385a6450fab8fd2b303aa71360d52ead42d1ce7f9132aa9505024.
