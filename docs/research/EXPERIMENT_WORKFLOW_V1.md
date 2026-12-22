# JoSIM 实验工作流 V1

> 2026-12-22 服务器 V2 补充。普通服务器结果按合同 §XV 本地登记；正式归档和既有任务遵守原冻结要求。科学解释仍需 `SCIENTIFIC_REVIEW_AUTHORIZED`。

## 1. 目的与适用范围

本文是项目未来新建 JoSIM/BVM 实验的规范性流程与目录结构。它冻结的是
实验执行、证据保存、可视化和人工审阅的工作顺序，不改变任何已经完成的
历史实验、raw、报告、指标定义或科学结论。

本文不替代以下更高层或专门的约束：

- docs/HANDOVER.md 与 memory/project-todo.md；
- research/WORKFLOW.md 以及冻结的 josim-handoff/v1；
- 已接受的 metric、source、实验合同和独立审计；
- 现有历史实验目录中的原始协议。

旧实验不因本规范发布而批量迁移。若旧实验需要补图或补分析，应在原实验
语义和原始证据不变的前提下，建立明确的 task-local 修订记录。

本文件是当前 active workflow；强制证据项和风险分级由
`docs/EXPERIMENT_CONTRACT.md` 定义。`docs/research/COMPACT_WORKFLOW_V2.md` 是
历史兼容说明，不是新的默认入口。实验风险字段为
`experiment_risk_level: QUICK | NORMAL | FORMAL`；它与
`Exploration/Candidate/Authority` research tier 和 `NORMAL/CRITICAL` 协作任务
风险彼此独立。通用 `scripts/bvm-exp.py` 当前仅支持 QUICK；不得声称它已支持
NORMAL/FORMAL，也不得把 QUICK 产物事后升级标记。

QUICK 用于小参数/激励方向检查；NORMAL 用于新拓扑、4×4 阵列或多级链路；
FORMAL 用于 Authority、Gate、metric freeze、route decision 或论文级量化主张。
各级继续遵守本合同的 raw/provenance/authorization/no-follow-up 约束；NORMAL
可按合同使用注册 focus probes、每 run 一组 classic figures、去重的 canonical
QA 和每个最终 ZIP version 一份 PACKAGE_QA。

## 2. 默认生命周期

普通服务器 QUICK/NORMAL 执行先预注册，声明 `delivery: server-local`，再：

    预检 → 核验并冻结输入 → JoSIM → 机械 QA → 必要可视化
      → 登记并回读验证 → STOP / AWAITING_SCIENTIFIC_REVIEW

FORMAL、其他原有执行模式和明确要求归档的任务依 §12 完成打包、校验和提交后停止。
只读查询不进入此执行链。

`SCIENTIFIC ANALYSIS` 不在默认执行链中。只有用户明确给出
`SCIENTIFIC_REVIEW_AUTHORIZED`，才在停止后的独立 review 阶段执行；该阶段
不授予新的 solve，也不改写已提交的 evidence ZIP。

顺序有三条硬约束：

1. 只有冻结并已登记的 executed deck 才能进入物理运行；
2. 按合同风险级别生成 standalone figure group；只有 preregistered comparison
   才要求追加 focused comparison；
3. 完成登记或适用的完整交付后必须停止。代理不得因为结果“看起来
   符合预期”自动分析、扩展参数、改变路线或启动下一项实验。

普通 Exploration 可以使用本流程的完整证据结构，但结果仍然只能保持在
相应证据等级；本流程本身不会把 Exploration 自动提升为 Candidate、Formal
或 Authority。

## 3. experiment.yaml：运行前的最小合同

每个新实验必须在运行前写入 experiment.yaml，至少包含：

- experiment_id：稳定、唯一的实验标识；
- experiment_risk_level：QUICK、NORMAL 或 FORMAL；
- question：一个可判定的主要科学问题；
- source_class：canonical、historical、exploratory 或其它明确来源类别；
- authority_boundary：哪些文件/结果可以作为证据，哪些不能外推；
- run_set：完整 condition 列表和每个 condition 的唯一名称；
- changed / frozen：本轮改变项和明确保持不变的项；
- topology、器件参数、模型、刺激语义、极性和负载；
- 时间步长、停止时间、保存起点和时间窗口；
- 精确 probes、单位、方向和预期的 raw QA；
- standalone/comparison visualization 的 visual authority；
- interpretation_ceiling：本轮最多允许支持到什么结论；
- prohibited_followups：人工审阅前禁止的后续动作；
- human gate 的初始状态。

推荐的最小写法如下，具体物理语义必须按实验填写，不能照抄占位值：

    experiment_id: <stable-id>
    experiment_risk_level: QUICK | NORMAL | FORMAL
    question: <one primary question>
    source_class: historical | canonical | exploratory
    authority_boundary:
      evidence: [raw, analysis]
      not_proven: [<explicit limits>]
    run_set:
      - condition: <condition-name>
        state: <state>
    changed: [<one or more preregistered changes>]
    frozen: [<topology, source, load, solver, timing, ...>]
    windows: []
    probes: []
    expected_qa: []
    interpretation_ceiling: <bounded statement>
    prohibited_followups: [<actions requiring new authorization>]
    scientific_review_authorization: NOT_GRANTED
    delivery: server-local  # 仅新普通服务器任务；FORMAL 及归档使用原 package 合同
    visual_authority:
      renderer: scripts/josim-plot2.py
      layout: sep_comb
      color: dark
      phase: 2pi
    human_gate:
      state: AWAITING_SCIENTIFIC_REVIEW
      user_reviewed: false
      next_step_authorized: false
      automatic_next_experiment: false
      next_action: STOP

## 4. 默认目录结构

新的实验默认使用下列结构：

    test/exploration/<experiment>/
    ├── experiment.yaml
    ├── generate_decks.py
    ├── run.sh
    ├── runs/
    │   └── <condition>/
    │       ├── deck.cir
    │       ├── raw.csv
    │       ├── run.log
    │       └── metadata.json
    ├── analysis/
    │   ├── preflight.json
    │   ├── raw_qa.json
    │   ├── deck_diff_qa.json
    │   ├── provenance.json
    │   ├── execution_summary.json
    │   ├── transformation_registry.json
    │   ├── visualization_manifest.json
    │   ├── visualization_qa.json
    │   └── run_summaries/
    ├── plots/
    │   ├── runs/
    │   └── comparison/
    ├── RESULT_BRIEF.md
    ├── human-gate.yaml
    ├── EVIDENCE_MANIFEST.md
    ├── SOURCE_MANIFEST.json
    ├── RAW_ANALYSIS_HANDOFF_MANIFEST.json
    └── handoff/  # 仅完整交付
        ├── <experiment_id>_raw_handoff.zip
        └── PACKAGE_QA.json

目录名和 condition 名必须能从 experiment.yaml 反查。NORMAL 可采用紧凑目录；
重复 mechanical QA 可合并为一个 canonical result set，但不得删减合同检查项。
优先把哈希、命令、
solver、时间步长、artifact 状态和来源写进 metadata.json 与
provenance.json，不再为每个普通 Quick 机械地堆叠
command.txt、hashes.sha256、raw-sha256sums 和大量重复 QA 碎片。
若某个正式合同另有要求，以该合同为准。

### 4.1 Executed deck 的唯一权威

solver 实际执行的网表必须是：

    runs/<condition>/deck.cir

未来 run.sh 直接执行这个冻结 deck。不得先把
inputs/<condition>.cir 复制到别处再执行，也不得让 run.sh 在执行前
静默修改、补写或重排 runs/<condition>/deck.cir。若需要重新生成 deck，
必须建立新 attempt 或新实验，并重新完成预注册和提交。

## 5. 两阶段 preflight

### 5.1 Static preflight（运行前）

static preflight 必须在 physical run 前检查：

- 工作树是否满足本轮要求；
- Git HEAD、source identity、模型和 solver identity；
- 所有 condition 的 runs/<condition>/deck.cir 是否已存在；
- include、模型、节点、probe、单位、极性、时间步长和停止时间；
- experiment.yaml 与 deck 的 changed/frozen 内容是否一致；
- 输出 raw/log 是否已存在，是否会造成覆盖；
- 预注册的 QA、窗口和解释上限是否可机械执行。

static preflight 失败时不得运行物理仿真。失败应先修复合同或建立新
attempt，不能把失败状态掩盖成“运行成功”。

### 5.2 Post-run preflight（运行后）

每个 run 完成后，必须独立检查：

- solver exit code；
- raw 是否存在、非空、可解析；
- 时间列单调、单位和网格是否符合预注册；
- header/probe 是否完整、没有未声明的重复列；
- deck/raw/log/metadata 的 hash 链是否一致；
- 仿真过程中是否出现未声明的 solver/model warning；
- standalone plot 所需信号是否全部存在。

post-run preflight 失败的 artifact 必须标记为 ARTIFACT_INVALID，保留
原始文件，并禁止进行物理解释。修复分析或工具后，只能对不可变 raw
重新 QA；不能因为分析程序此前退出 1 就重跑物理仿真。

## 6. run.sh 最小要求

新的 run.sh 至少应具备：

    set -euo pipefail

并按顺序执行 solver 检查、clean-worktree 检查、冻结 deck 检查和
static preflight。它必须：

- 使用项目冻结的求解器，记录实际二进制、版本、SHA-256 和运行库；服务器可使用同一二进制的私有加载器，不能只记录包装器；
- 拒绝覆盖已存在的 raw、log 或 metadata；
- 记录实际 command、exit code 和运行时间；
- 不生成新的 deck，不修改冻结 deck；
- 在没有明确授权时不扩大 run set。

run.sh 可以调用共享脚本，但科学判断和实验语义必须在
experiment.yaml/task-local analysis 中可读地保留。

## 7. 每个 run 的 metadata.json

每个 condition 至少记录以下字段：

    schema: <schema-version>
    condition: <condition-name>
    state: <state>
    source_class: <source-class>
    git_commit_before_run: <commit>
    created_at: <local timestamp with timezone>
    solver:
      path: <path>
      version: <version>
      sha256: <hash>
    command:
      argv: []
      exit_code: 0
    paths:
      deck: runs/<condition>/deck.cir
      raw: runs/<condition>/raw.csv
      log: runs/<condition>/run.log
    hashes:
      deck_sha256: <hash>
      raw_sha256: <hash>
      log_sha256: <hash>
    numerics:
      timestep: <value>
      stop_time: <value>
    model_warning: []
    artifact_status: VALID | ARTIFACT_INVALID

时间戳必须是真实创建时间，不得使用未来时间或事后伪造运行时间。

## 8. 共享测量逻辑与 scientific-review opt-in

稳定、可复用的 raw 读取、时间网格、相位转换、波形比较、KCL 和严格事件
测量逻辑应优先下沉到 scripts/bvmtools/。默认执行只允许 raw/provenance/
mechanical QA 和已注册的 arithmetic consistency check；波形指标、事件分类、
参数排序、机制解释和结论必须等用户明确给出
`SCIENTIFIC_REVIEW_AUTHORIZED` 后，写入独立、版本化的 scientific-review
artifact。实验特有的窗口、对照语义和解释上限仍保留在 task-local 的
analysis/ 与报告中，但默认结果不得替 review 做科学判断。

必须保持下列测量不变量：

- JoSIM 的 P(...) raw 值是弧度；
- 只有在数值上明确计算 phase_rad / (2*pi) 后，才能标成 phase turns；
- phase displacement、voltage-area、局部 activity 或 local JJ event
  都不能自动写成 SFQ count 或 downstream transport；
- comparison 只在同一 signal、同一方向、同一窗口和 exact time grid
  上进行；不允许为了画图静默插值；
- PASS、FAIL、INCONCLUSIVE 与 ARTIFACT_INVALID 必须保持区分。

## 9. 可视化规范

每个 physical run 都需要可人工审阅、可反查 raw SHA 的 standalone 描述性
可视化。QUICK/NORMAL 默认每 run 一组 `CLASSIC_LOCKED` focus figures；一组可
包含 whole-run overview 和已注册的 focused-window panels，使用
`scripts/josim-plot2.py` 与仓库既定的 `sep_comb/dark/-j 2pi`。图组只使用已
冻结的 probes 和 signal schema。只有 comparison 属于 preregistered 问题、
metric 或 acceptance evidence 时，才必须另外生成 focused comparison，并在
manifest 记录 case 顺序、信号、单位、grid 和插值状态。FORMAL 保留
standalone-first、claim-relevant full internal view 及需要的 comparisons。

服务器当前 `bvm4x4_t1_d2ff_v1` 按合同 §VI 使用本系列 stacked，优先 SSH 查看；
按需重画用原运行快照和独立图目录，不补跑 JoSIM。下列通用布局适用于其他未指定系列。

若项目已有 visual authority，新的图必须继承其 renderer、layout、theme、
signal order、phase unit 和 naming。BVM 默认 visual authority 为：

    renderer: scripts/josim-plot2.py
    layout: sep_comb
    color: dark
    phase: -j 2pi

也就是 P(...) 仍保留 raw radians，图中只有经过 rad/(2*pi) 数值转换
后的轴或标签才能写 turns；turns 不是 SFQ 数量。图只展示支持当前问题的
关键数据，不以全信号堆叠替代证据选择。

BVM→QB→JTL 的 FORMAL system-chain visualization 使用 V2.1 的五层 schema：
`01_SIGNAL_TIMING`、`02_BVM_STATE`、`03_JSL_CHAIN`、`04_QB_STATE`、
`05_JTL_CHAIN`。每层都必须声明 `INPUT BOUNDARY`、`INTERNAL STATE` 和
`OUTPUT BOUNDARY`，并有 whole-run overview 与 registered focused windows。
Standalone 与 comparison 共享同一 signal ordering；缺失 probe 记录为
`UNKNOWN`，不伪造 top-level node，也不默认生成 mechanism/dashboard 图。
QUICK/NORMAL 的精简图组不得替代 raw 或缺失的 probe evidence。

## 10. 历史 incident 规则

如果 solver exit 为 0，但由于 preflight 或 analyzer bug 导致分析退出 1：

1. 保留原 raw、deck、log 和当时 metadata；
2. 不重跑 physics；
3. 修复工具或分析代码；
4. 对同一个不可变 raw 重新执行 post-run QA；
5. 在报告中记录 incident、修复前后命令和新的 QA 结果。

工具修复不等于物理结果被重新验证；物理解释仍须以新的 QA 和审阅结果为
依据。

## 11. 人工理解门

本地证据登记或规定的完整交付完成后的默认状态是：

    state: AWAITING_SCIENTIFIC_REVIEW
    lifecycle: EXPERIMENT_COMPLETE
    user_reviewed: false
    next_step_authorized: false
    automatic_next_experiment: false
    next_action: STOP

只有用户明确给出 `SCIENTIFIC_REVIEW_AUTHORIZED`，才能进入独立科学审阅；
只有另一个明确授权才可注册新的 physical solve。代理不能自行把
AWAITING_SCIENTIFIC_REVIEW 写成 REVIEWED、把 Quick 结果升级成
Formal/Authority，或执行任何由结果诱发的 follow-up。

## 12. Evidence package 与提交

新普通服务器执行按合同 §XV 逐项登记、复核并保留原始证据，默认不产生 ZIP，
不提交大文件，不复制到 Windows，不触发 Drive。登记与 Research Bridge 授权分离。
完整交付和原合同规定打包的 physical-solve work unit MUST 生成
immutable evidence ZIP 和 detached PACKAGE_QA。ZIP 至少包含 experiment.yaml、
PREFLIGHT.md、experiment_risk_level、probe manifest、所有 authorized run 的
`deck.cir`/`raw.csv`/`metadata.json`/`run.log`、experiment-local source closure
或 `SOURCE_MANIFEST.json`、canonical mechanical QA/provenance、standard
visualization manifest/QA、per-run navigation、`EVIDENCE_MANIFEST.md` 和
`RAW_ANALYSIS_HANDOFF_MANIFEST.json`。HTML 默认可留在本地并按合同/用户约定
排除。PACKAGE_QA 必须重新打开 ZIP 并复算 raw/deck SHA-256；每个最终 ZIP
version 对应一份 PACKAGE_QA；member/scope/bytes 改变后要生成新版本和新 QA。
失败时不得 commit，必须标 `ARTIFACT_INVALID` 并 STOP。

新服务器任务按合同 §XV 在服务器保留原包与包外 QA，Git 默认仅提交获准的轻量索引、
字节数、相对路径和 SHA-256。其他冻结工作流沿用约定的提交方式。归档不可改写；
后续 scientific review 只引用相同 package SHA。
历史实验、历史 ZIP 和 legacy protocol 不批量迁移。

### 12.1 CIM Drive 分层归档

只有明确授权执行 Drive 交付时才进入本节。CIM 用户授权的 `RAW_ANALYSIS_ONLY` 适用于 E2 混合权重批次及其后的 CIM Drive 归档。Drive ZIP 的成员为一个 `RAW_ANALYSIS_HANDOFF_MANIFEST.json` 和每个登记运行的 `raw.csv`、`probe_manifest.csv`、`manifest.json`。总 manifest 绑定实验 ID、GitHub 复现 commit、运行路径、配置、原始数据大小与 SHA-256、采样信息、探针端点和单位。

GitHub 复现 commit 包含实验定义、网表、激励、冻结源、执行脚本、配置、日志、机械 QA 与索引。原始文件和 HTML 保留在本地。重新打开 ZIP 核验严格成员清单、CRC、成员哈希、原始数据哈希链和整包 SHA-256，并检查复现文件在所绑定 Git commit 中；ZIP 外保存 detached PACKAGE_QA。实际上传后读回文件 ID、父目录、大小及 SHA-256，归档回执随索引提交。

这是 CIM Drive 交付方式的用户授权覆盖。其他工作流继续使用其既有合同。历史自包含包和历史回执各自保留原记录。

## 13. 提交纪律与非目标

预注册和流程改动应先形成独立、可审阅的 commit；在 clean worktree 上才
开始物理 run。实验完成后，代码、analysis、manifest 和报告的修改按主题
使用聚焦 commit，server-local 产物仅登记；raw/deck/log 不得被 cosmetic 重写。

本规范不要求回头重构历史实验，也不授权任何具体的 canonical BVM 替换、
QB/JTL/T1 实验、参数优化、sweep、timestep convergence 或论文级结论。
这些都必须由新的明确授权、对应的预注册和人工审阅来决定。

当前规范状态：ACTIVE / V1。
