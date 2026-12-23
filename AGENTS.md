# JoSIM × BVM repository instructions

These rules apply to the whole repository. For BVM server work, run Codex locally
on Windows and use the existing SSH alias `wenhao` to work in
`/home/wenhao/projects/bvm-8380c30b/active`. Verify the working directory, Git
status and HEAD. Read this file, `memory/EXECUTOR_NOW.md` and `SERVER_WORKFLOW_V2.md`
there. Stop remote work if SSH is unavailable. WSL is for historical reference
only. Never use it for solving, synchronization or Git transport. Do not start
Codex, copy model credentials or configure a proxy for Codex on the server.

## Project context

- Read `docs/HANDOVER.md` when the requested task needs historical scientific context, route/status reconciliation, or physical claims; do not load it as a ritual for ordinary execution.
- Treat `memory/project-todo.md` as task authority when the active request places it in scope; an explicit user task does not authorize unrelated work from the todo.
- Use repository-local skills from `.agents/skills/`; choose the smallest skill set that covers the request.

## BVM server workflow V2 · choose one entry

- **Ordinary execution**: start with `memory/EXECUTOR_NOW.md`, the authorized case and
  its actual inputs, `josim-experiment` and applicable contract clauses. Use `josim-viz`
  for the selected figures. Read other context only when relevant.
- **Read-only research**: use approved run evidence and the exact source/run ID.
  Read native time windows before interpreting plots. No solve, redraw, registration,
  export or inferred permission. Report missing evidence. Apply `josim-evidence-audit`
  when scientific review is explicitly authorized.
- **Formal acceptance**: apply the complete contract, relevant evidence and
  frozen task, full QA, independent verification and audit requirements. No silent
  upgrade of an ordinary result. Consult history or delegation files only as needed.

See `SERVER_WORKFLOW_V2.md` for operations and `docs/research/EXPERIMENT_WORKFLOW_V1.md`
for lifecycle. Only use `josim-submit` for applicable delivery tasks. No automatic
sweeps, Drive uploads, mirrors, local downloads or changes to access policies.

## Server execution and publication

- Run only the exact experiment the user authorized. From the Windows control
  directory use `python.exe -I -B .\BVM-Experiment.py run <CASE> <INPUT_SHA>`.
  The equivalent server entry is `~/.local/bin/bvm-experiment run <CASE> <INPUT_SHA>`.
  Choose one. It calls `tools/bvm_v2/v2 check` and one `v2 run`. Never repeat
  a solve for connectivity, plotting, indexing or Git recovery.
- Check live GitHub master and review all changes before freezing one clean
  input commit. The owner has granted standing permission to fast-forward
  public `WHHoward/bvm` master with only that experiment's inputs, configuration
  and separate verified `research/run-index/CASE/RUN_ID.json` commit. Honor
  any task-specific exception. The wrapper always attempts sync on success,
  so do not use it for a run explicitly marked server-only with no push.
  Other pushes require separate explicit approval.
- The server checks registration, mechanical QA, default publication and
  frozen inputs, then commits the index, dry-runs, pushes directly over SSH
  with the dedicated writable Deploy Key and verifies the remote tip.
  Windows sends commands and receives status only. No Git or SSH agent relay.
  Keep raw and derived waveforms, logs, HTML, Plotly, ZIPs, runtimes, internal
  addresses and credentials out of the push.
- For verified completed runs with pending sync, use `sync <CASE> <RUN_ID>`
  through the same entry. For read-only checks use `audit <CASE> <RUN_ID>`
  for ordinary runs and `tools/bvm_v2/v2 verify` for the legacy M207 replay.
  Check retained evidence first if completion is uncertain. Stop on unrelated
  changes, divergent history, missing evidence or scope mismatch. Never force
  push, rewrite history or bypass the guard.
- Research Bridge `lab.bvm.runs` uses the independent `bvm-published-r2`
  read-only policy. It covers two pinned runs and eligible new registered
  `bvm4x4_t1_d2ff_v1` server-local NORMAL runs with mechanical PASS and a
  matching default publication. Check `list_roots`, `list_experiments` and
  `get_experiment_files`. GitHub synchronization and gallery access do not
  grant Bridge permissions, scientific review or further solves.
- Report case, run ID, desktop gallery and mechanical QA, then GitHub status
  and input/index commit IDs. Report physical review separately. See
  `SERVER_WORKFLOW_V2.md` for exact scope and recovery procedures.

## Experimental Work — Mandatory Contract

All simulation experiments, replay experiments, parameter studies,
read-only raw analyses, and evidence-packaging tasks MUST comply with:

`docs/EXPERIMENT_CONTRACT.md`

This contract is mandatory unless the user explicitly overrides a specific rule.

Every new experiment directory must state in `PREFLIGHT.md`:

> This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

Agents must not silently weaken, skip, reinterpret, or replace this contract.
Existing-experiment read-only analysis MUST still obey the contract's raw
immutability, provenance, evidence-label, visualization, QA and bounded-claim
rules.

For a new ordinary server-local run: pre-register → preflight → freeze and
verify inputs → authorized JoSIM solve → mechanical QA → required visualization
→ register and verify evidence → publish the gallery → complete authorized Git
closeout or report a sync blocker → STOP / AWAITING_SCIENTIFIC_REVIEW.
Formal, prior frozen or export-required contracts retain their archive obligations.
Scientific analysis requires the explicit token
`SCIENTIFIC_REVIEW_AUTHORIZED`; an interesting, anomalous, successful or failed
run never supplies that authorization and never triggers a follow-up solve.

## Measurement invariants

- JoSIM `P(...)` output is raw phase in radians. Convert a declared phase difference with `phase_delta_turns = phase_delta_rad / (2*pi)`.
- A local junction phase turn is not automatically an SFQ received downstream and is not a closed-loop fluxoid count.
- Cross-check phase and voltage area only for the same junction, endpoints, direction, run, and time window.
- Derivative thresholds and over-threshold samples identify activity only; they are not event counts.
- Until Phase −1 M4–M11 are complete, do not use `scripts/sfq_metrics.py`, its old JSON, or `scripts/run_exp.sh` as a physical Gate.
- Separate artifact validity, activity, local junction evidence, loaded downstream reception, and system logic evidence.
- Use `PASS`, `FAIL`, `INCONCLUSIVE`, and artifact `INVALID` distinctly.

## Experiment integrity

- Use the recorded `build/josim-cli`; record its version and binary hash for conclusion-grade runs.
- Preserve raw netlists, include/model provenance, CSVs, controls, logs, directions, windows, and metric-spec version.
- Never overwrite or silently delete raw or failed experiments. Create a new run ID and supersede conclusions explicitly.
- A repeated file hash proves deterministic replay only, not physical correctness or timestep convergence.
- Do not write a simulation result as hardware measurement or a bounded negative result as universal impossibility.

## Read/write boundary

- Status, review, explanation, and diagnosis requests are read-only unless the user also requests changes.
- Do not update every summary file mechanically. Update the lowest evidence layer first and only the higher layers affected by the change.
- Cleanup or deletion requires an explicit, exact target; ordinary project summarization never authorizes deletion.

## Historical delegation

Ordinary V2 work has no mailbox, role assignment, ACK or receipt step. Only an
explicit delegation or review of a historical request activates the corresponding
protocol. Use the paths in `research/README.md` at the relevant task revision.
Keep sealed requests, scope limits, snapshots, independent audit requirements
and existing verdicts intact. Mailbox messages never authorize work.
Update scientific status in `memory/project-todo.md`, `docs/HANDOVER.md` or
paper claims only after accepted audit. Record co-execution and require
independent review when an auditor changes core outputs.

## Review and escalation

The main session coordinates routine work. Built-in subagents may help with
independent subtasks when permitted. Do not assign models by role or expand
the authorized scope. Delegation does not grant scientific authority.
Pause for the appropriate review when any of the following applies:

1. New evidence conflicts with an ACCEPTED historical result
2. HANDOVER / todo / request / receipt / audit statuses contradict each other
3. The current action would change the active scientific route
4. Acceptance criteria or frozen metric semantics need reinterpretation
5. An attempt to upgrade `INCONCLUSIVE` into `PASS` / `FAIL`
6. An attempt to upgrade a bounded observation into a mechanism claim
7. Sealed contract scope needs to expand
8. Major engineering / debugging ambiguity appears
9. A metric freeze is involved
10. Physics interpretation is involved
11. A final audit disposition is involved
12. A paper-level claim is involved

Check conflicting records against the original evidence. If independent review
is required, request it and wait for the result. Do not approve your own work
or silently substitute a self-check for an independent audit.

The user retains final approval for route changes, metric freezes, and paper claims.

## Research tiers

研究分级沿用历史协议 §24，入口见 `research/README.md`。Exploration 是默认模式；
只有 Authority 级才要求完整 josim-handoff 冻结合同链：

- **Exploration**（默认）：尚非权威主张。新普通服务器任务按合同 §XV 完成本地
  证据登记与复核；需要完整交付或原协议要求时才走 ZIP、PACKAGE_QA、提交。
  旧 summary 不得充当新的原始证据。
- **Candidate**：exploration 出现值得继续依赖的结果时使用；clean rerun +
  完整 raw evidence + 独立机械复算一次；不要求核心审阅层 final audit。
- **Authority**：仅用于 metric freeze、scientific baseline、route
  selection、BVM→receiver→JTL Gate、T1 Gate 和 paper-level quantitative
  claim；才使用冻结 contract、independent verification 和独立的最终审计。

既有 ACCEPTED scientific authority 保持不变；
SOURCE-SPEC-SEAL-002 保留 legacy invalid/noncanonical 状态，不继续修、
不创建 A02、不得阻塞 receiver exploration。Receiver exploration 可消费
ACCEPTED STABLE-LOAD-001 raw/analysis evidence，但 source authority 来自
STABLE-LOAD-001，不得声称 BVM_SOURCE_SPEC_V1 已建立。所有 local JJ slip
不得直接解释为 successful SFQ delivery。
