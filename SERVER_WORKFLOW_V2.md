# BVM 服务器工作流 V2

Windows 本地运行 Codex，通过已有 SSH 别名 `wenhao` 向服务器 `active` 发出命令并接收状态。输入、求解、QA、绘图、登记、发布和 Git 操作均在服务器完成。实验完成后，服务器按长期授权直接向公开的 [WHHoward/bvm](https://github.com/WHHoward/bvm) 同步本次输入、配置和运行索引。WSL 只作历史参考，不参与求解、同步或推送。

不得在服务器启动 Codex、复制模型凭据或为 Codex 设置代理。不得在 Windows 克隆实验仓库、转发 Git 数据或 SSH Agent。

## 进入与核对

```bash
ssh wenhao
cd /home/wenhao/projects/bvm-8380c30b/active
pwd
git status -sb
git rev-parse HEAD
git remote -v
cat AGENTS.md memory/EXECUTOR_NOW.md SERVER_WORKFLOW_V2.md
# 按任务读取相关技能，例如实验执行、绘图
cat .agents/skills/josim-experiment/SKILL.md .agents/skills/josim-viz/SKILL.md
V=tools/bvm_v2/v2
C=M207_T200
ID=20261222_161807_kUoj0h
"$V" verify "$C" "$ID"
```

每次科研任务前，本地 Codex 都要经 SSH 实际读取上述远端规则和适用技能。新增网表、配置、Git 输入提交、求解、机械 QA、绘图、登记与发布均在服务器完成，由服务器入口调用 `tools/bvm_v2/v2`。SSH 不通时停止远程操作并说明，所外先检查 aTrust 或所内网络连接。
同一 Git 库的 `../JoSIM` 保持迁移基准 `8380c30b`，`../replay` 保持 M207 输入 `07137c10`。
`../bvm check` 只检查旧复现。不要在这两个旧工作树切换分支、套用新流程或修改旧结果。

## 网络和 Git 目标

- 打开服务器交互式 Bash 和实验同步前会按需检查 ICT 认证。`~/.local/bin/ict-online status` 只查状态。`~/.local/bin/ict-online ensure` 仅在明确离线时尝试登录，已在线则跳过。登录未确认时暂停重试，排查网络和凭据，不记录账号、密码、私钥或令牌。
- `active` 的 `origin` 拉取地址为 `https://github.com/WHHoward/bvm.git`，推送地址为 `git@whhoward-bvm:WHHoward/bvm.git`。只有 `bvm` 使用可写 Deploy Key，其他已配置的 WHHoward 仓库使用各自的只读密钥，不参与自动同步。
- 冻结输入前在服务器核对实时分支。先确认地址符合上面的配置，再比较下列命令的提交号。`origin/master` 是本地缓存，不能代替实时查询。

```bash
git remote get-url --push --all origin
git ls-remote --exit-code "$(git remote get-url --push origin)" refs/heads/master
git rev-parse HEAD origin/master
```

## 查看修改记录

Windows 的 `BVM-server` 是控制目录。实验提交保存在 SSH 工作区 `active` 的 `master` 分支。
在该工作区的终端查看最近提交和改动文件，或从 Windows 运行下面的只读命令。

```powershell
ssh wenhao "cd /home/wenhao/projects/bvm-8380c30b/active && git status -sb && git log -8 --oneline --decorate --stat"
```

VS Code「源代码管理」中的更改列表只列未提交文件，已提交的记录在提交图里。
领先数以服务器本地缓存的 `origin/master` 为准。GitHub 当前分支可能已有新提交。
输入提交、运行 ID 和证据位置见[运行索引说明](research/README.md)。

## 看图

首选双击 Windows 桌面「BVM 实验图集」。如需单独查看 M207，可在旧查看器目录双击 `M207_T200.cmd`，或在 PowerShell 执行：

```powershell
.\bvm-view.cmd M207_T200 20261222_161807_kUoj0h
```

入口从服务器读取已发布的默认图集。保留窗口，浏览器内缩放、平移、悬停、重置。
按 Enter 或 Ctrl+C 关闭，空闲 60 分钟也会停止。每次启动产生新的本机链接，请勿转发。
如浏览器没有自动打开，加 `--no-browser` 并在本机打开终端打印的链接。首次使用需要 Windows OpenSSH、py -3、已验证的 SSH 主机及当前网络权限。

仅在需要新视图时，服务器执行：

```bash
"$V" redraw "$C" "$ID" --page res.html --window-ps 1940 2060
```

省略页面和窗口可按原图组重画。输出会给出新的 `--plots plots_ID` 参数，Windows 使用
`.\bvm-view.cmd CASE RUN_ID --plots plots_ID --page res.html` 打开。只读原始数据、不重求解。
绘图窗口以 ps 为单位，左闭右开。默认每路一行，T1、D²FF、Result 全程，OUT 按笔次注册窗口。相同纵轴组保留共同尺度。
图组在服务器专用目录内单独发布。只发布已登记的白名单 HTML 与共享 JS。浏览器按需接收页面内容，无需预先复制或本地保存完整图集。

## 让 ChatGPT 查数据

Research Bridge 的 `lab.bvm.runs` 使用两端一致的 `bvm-published-r2` 只读策略。当前策略固定以下两次运行的登记摘要。

- `M207_T200/20261222_161807_kUoj0h`
- `SEQ207_0_450_207_T200/20261222_194643_ulOzKZ`

同系列的新运行同时满足以下条件时自动纳入，无需逐次申请。

- 属于 `bvm4x4_t1_d2ff_v1`，登记时间晚于 `future_after_utc`，且未列入排除项。
- 来源为 `server-local`，风险级别为 `NORMAL`，机械 QA 为 `PASS`，状态为 `AWAITING_SCIENTIFIC_REVIEW`。
- 默认图集已经发布，登记、raw 和图页摘要匹配。

GitHub 推送成功与否不决定 Bridge 权限，索引中的 `separate grant required` 表示另有独立授权策略。

1. 调用 `list_roots` 确认 `lab.bvm.runs`，再用 `list_experiments` 匹配完整用例名和运行 ID，最后按 `get_experiment_files` 返回的文件名和路径操作。未列出、离线或版本不明时停止并说明，不回退到 WSL。
2. `get_experiment_config` 查配置、事件表和探针，`get_experiment_result` 查摘要和 QA，`get_experiment_logs` 查过滤日志。波形限 `raw.csv` 和三张派生状态表。运行内的 `file` 与带实验前缀的 `path` 不可互换。不要传工作目录、主机名或命令。
3. 只读授权不含写入、求解、补图、打包、导出或科学判读。图集可见、单独登记或追加补图均不扩大权限。两端策略不一致时拒绝读取。仅在另获授权时调整策略，例如用 `exclude` 排除指定运行、将 `future_after_utc` 设为 `null` 关闭未来纳入，或将 `enabled` 设为 `false` 停用本根。

以下为已固定的 M207 查询示例。

```json
{"root":"lab.bvm.runs","experiment":"M207_T200/20261222_161807_kUoj0h","file":"EVENT_INDEX.csv"}
```

先将 root 和下例 path 交给 get_waveform_info，再将返回的 version 加入 read_waveform：

```json
{"root":"lab.bvm.runs","path":"M207_T200/20261222_161807_kUoj0h/raw.csv","signals":["V(OUT_B0)","V(OUT_B1)","V(OUT_B2)","V(OUT_B3)","V(OUT_B4)","V(OUT_B5)","V(OUT_B6)","V(OUT_B7)","V(OUT_B8)","V(OUT_B9)"],"start":"2e-9","end":"2.06e-9","mode":"raw","max_points":40}
```

MCP 时间按 s，双端包含。按相同版本、信号和窗口传回 next_cursor 续页。一次最多 12 列、500 点、20,000 字节，先读小窗。
本根只提供 raw 模式。P(...) 保留 rad。三张派生表是平台去冗余后的电流轨迹，不能按行号跨表对齐。
来源、单位或授权不明时停止并说明缺口。

## 新实验与自动同步

只有用户明确指定的实验才可求解。只读检查、分析、重画或 GitHub 同步均不授权新求解。若用户明确要求本次不推送，须在求解前按例外选择仅服务器执行的 V2 流程，不能调用会自动同步的 `bvm-experiment run` 或 Windows 等效入口。

普通服务器任务先冻结问题、指标、输入和证据要求。按 [实验合同](docs/EXPERIMENT_CONTRACT.md) 和 [流程](docs/research/EXPERIMENT_WORKFLOW_V1.md) 明确风险级别。
目前服务器执行器仅支持当前系列的 R3 NORMAL、12 路 PWL 驱动、已登记的四类默认图、完整哈希及共用 `run_full_state.sh`。新用例必须在预检文件分别写明
`experiment_risk_level: NORMAL`、`delivery: server-local`、`authorized_case: 实际用例名`，且执行前已明确授权。
预检还须包含合同声明、精确求解范围、时间网格与允许间隔、探针、方向、0/1 对照和必要容差。不得为跳过旧合同而给历史用例补标。
其他系列、正式任务或特殊检查用各自的冻结协议。

### 冻结输入并选择一个入口

1. 确认 `active` 位于 `master`，工作树干净，起点与 GitHub 实时 `master` 一致。仅暂存本次用例的网表、器件源文件、配置、刺激、探针、预检和清单等输入。用 `git diff --cached` 逐项审核后做一个独立输入提交，记录 `git rev-parse HEAD` 的完整 SHA。排除无关工作、凭据、内部地址和运行产物。
2. 下表每行的两个入口等效。Windows 命令在本机 BVM-server 控制目录执行，服务器命令使用 `~/.local/bin/bvm-experiment`。同一操作只选一列。`<CASE>`、`<INPUT_SHA>`、`<RUN_ID>` 分别替换成实际用例名、完整输入提交号和实际运行 ID。

| 任务 | Windows PowerShell | 服务器 Bash |
| --- | --- | --- |
| 新实验，含同步 | `python.exe -I -B .\BVM-Experiment.py run <CASE> <INPUT_SHA>` | `bvm-experiment run <CASE> <INPUT_SHA>` |
| 完成或重试同步，不求解 | `python.exe -I -B .\BVM-Experiment.py sync <CASE> <RUN_ID>` | `bvm-experiment sync <CASE> <RUN_ID>` |
| 只读核查，不提交或推送 | `python.exe -I -B .\BVM-Experiment.py audit <CASE> <RUN_ID>` | `bvm-experiment audit <CASE> <RUN_ID>` |

服务器私有程序位于 `../v2-store/sync/`。`run` 先核对分支、地址和输入 SHA，再调用 `tools/bvm_v2/v2 check`。预检通过后只调用一次 `v2 run`。不要在该命令前后另跑求解器。V2 继承调用方的 CPU 亲和性和调度优先级。当前 JoSIM 二进制未启用 OpenMP，解除绑核不会让串行求解自动并行。保持原求解器、网表、时间网格和保存精度。

### 默认后处理与校验

- 按完整 CSV 行切分，最多 8 个进程并行检查所有原始列。按原顺序合并时间、驱动和画图所需的列。驱动容差、非有限值、时间网格和检查窗仍逐项核验。
- 最多 4 页并行绘制。沿用原版 `scripts/josim-plot2.py`、同组纵轴、半开窗和精确恒值平台规则。临时绘图输入按 17 位有效数字导出并逐位回读，不抽点。图组内的 `PROBE_MAP.csv` 明确标出 `html_pages` 列。
- 绘图时另从原始 CSV 独立回读全部显示列一次，逐页核对状态、时标、曲线和纵轴。原始数据前后 SHA-256、登记逐项复核、同步前复核及发布副本的刷盘回读仍保留。只有所有文件成功后才生成发布清单。
- 并行度受进程可用 CPU 限制。数值库保持单线程，按需重画仍使用历史快照的 `--html-only` 路径。

### 同步范围与故障处理

- 用户已长期授权上述实验范围的自动同步，遵循当次任务的明确例外。服务器复核登记、机械 QA、默认发布、冻结输入和索引一致性，将 `research/run-index/CASE/RUN_ID.json` 单独提交。自动推送只允许该次输入与配置提交及其紧随的索引提交。
- 服务器使用 SSH 查询实时 `master`，先试推，再快进推送，回读 GitHub 并核对 `HEAD`、`origin/master`。若远端已是目标提交，核对一致后结束。普通文档、工具维护等无关提交不在自动授权内。经过明确授权并审查的手动推送才可使用 `BVM-Push.py`，不得用它绕过实验检查。
- 若断线或运行状态不明，先查 `CASE/results/RUN_ID/`、已有启动记录和登记状态。每个用例和输入 SHA 只允许一个启动记录。保留失败现场和有效 raw，后处理仅基于同一份 raw 修复，不覆盖、不删除、不重跑。
- 已通过原 V2 入口成功运行但未同步，或推送中断时，使用 `sync` 补同步。仅核查普通服务器运行用 `audit`。早期迁移复现 M207 使用上面的 `v2 verify`。缺少证据、出现无关提交、分叉、地址或范围不符时停止并报告，不强推、不改写历史。
- 收尾先报告实验名、运行 ID、桌面「BVM 实验图集」入口和机械 QA，再报告 GitHub 同步状态、输入提交与索引提交号。物理判读单列，停止在 `AWAITING_SCIENTIFIC_REVIEW`。

## 登记、归档和版本

- 服务器在当前系列的 `CASE/results/RUN_ID/` 保存原始结果，工作树外的 `../v2-store/` 保存登记、QA 和发布副本。`"$V" index "$C" "$ID"` 可输出轻量索引供核对。不要整目录暂存。
- 原始和派生波形、结果目录、日志、HTML、Plotly、临时文件、运行库、Python 和 ZIP 留在服务器。默认不打包、不上传 Drive、不下载实验产物。
- 正式基线、对外交付、迁移、长期归档、获准接口无法交付证据或明确导出时才按需归档。`"$V" archive "$C" "$ID" LABEL` 仅预览。加 `--write` 才写入 `../v2-store/archives/CASE/RUN_ID/LABEL/` 并逐成员回读、复算哈希、生成包外 PACKAGE_QA。Git 默认只提交经审核的索引、相对路径和摘要。它不推送或对外发送；正式冻结还需合同要求的独立审核及提交。不要重用标签或改写旧包。
- 稀疏检出保留原 Git 路径。需要未缓存的历史对象时，说明缺失路径并使用获准的来源，不经 WSL 补同步。

**工程 QA、原始波形观测、科学解释、物理验收和正式冻结相互独立。** 新实验及未批准的混合序列不因本指南而自动获得授权。
