# BVM 服务器执行入口

在 Windows 本地运行 Codex，通过 SSH 别名 `wenhao` 进入服务器 `active`。先核对目录、Git 状态和 HEAD，实际读取 [AGENTS.md](../AGENTS.md)、本页和[服务器工作流 V2](../SERVER_WORKFLOW_V2.md)，再读任务适用的技能、合同和用例。SSH 不通时停止远程操作。WSL 仅作历史参考，不求解、不同步、不推送。

## 选择操作

在 Windows 控制目录运行 `python.exe -I -B .\BVM-Experiment.py`，或在服务器运行 `~/.local/bin/bvm-experiment`。从下表选择参数，同一任务只用一个入口。

| 参数 | 适用场景 |
| --- | --- |
| `run <CASE> <INPUT_SHA>` | 用户明确授权的新实验。先核对 GitHub 实时 master，将输入和配置冻结成独立提交，传入完整提交号。入口调用 V2 预检和一次求解，完成机械 QA、绘图、登记、发布和自动同步。 |
| `sync <CASE> <RUN_ID>` | 已完成 V2 运行但同步未完成。复核证据，按需提交运行索引并补同步，不求解。 |
| `audit <CASE> <RUN_ID>` | 只读核查普通服务器运行的输入、登记和图集，不推送、不重画、不求解。迁移复现用 `tools/bvm_v2/v2 verify`。 |

若断线或状态不明，先查已有记录。保留 raw 和失败产物，禁止为后处理或推送失败重跑。遇到无关提交、分叉或校验失败，报告阻塞，不强推。

## 同步与查阅

- **GitHub**　除本次任务另有说明，每次实验完成后，服务器按长期授权直接向公开的 `WHHoward/bvm` 的 `master` 快进推送本次输入、配置和单独的运行索引提交，无需逐次确认。服务器通过专用可写 Deploy Key 推送。Windows 仅发命令、收状态。原始及派生波形、日志、HTML、ZIP 和运行库留在服务器。其他推送须单独授权。
- **连接**　所外按需连接 aTrust。服务器交互式 Bash 和同步阶段检查 ICT 上网认证。查状态用 `~/.local/bin/ict-online status`。不记录凭据，不循环试错。
- **看图与读数**　在桌面「BVM 实验图集」搜索运行 ID。[运行索引](../research/README.md) 记录证据位置。Research Bridge 按两端一致的 `bvm-published-r2` 策略开放 `lab.bvm.runs`。两次已固定的运行以及策略生效后登记、机械 QA 通过、默认图集发布且摘要匹配的同系列 `server-local` NORMAL 运行可按白名单只读查询。以 `list_roots`、`list_experiments` 和 `get_experiment_files` 实际结果为准。
- **交付**　先报用例、运行 ID、图集入口与机械 QA，再报 GitHub 同步状态及输入、索引提交号。物理判读单列。只读权限和 GitHub 同步都不授权科学解释或下一轮求解。

## 已登记的服务器运行

[当前系列](BVM_CURRENT_CONTEXT.md) 为 747 JJ 的 4×4 BVM、十位 T1、D²FF 和结果 DFF。M207_T200 复现与 SEQ207_0_450_207_T200 四笔连续仿真均已完成，机械 QA 通过，物理判读 PENDING。后续研究问题和下一步由用户与 ChatGPT 决定。
