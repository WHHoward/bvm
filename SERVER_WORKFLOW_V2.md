# BVM 服务器工作流 V2

在 Windows 本地运行 Codex，通过已有 SSH 别名 `wenhao` 操作服务器 `active`。Remote SSH 仅用于查看文件和摘要，不在服务器启动 Codex，不复制凭据或另设代理。服务器工作树的 Git 远端是 [WHHoward/bvm](https://github.com/WHHoward/bvm)。默认只在服务器提交，WSL 保留作历史参考。同步和推送都需另行授权。

## 进入与核对

```bash
ssh wenhao
cd /home/wenhao/projects/bvm-8380c30b/active
git status -sb
git rev-parse HEAD
cat AGENTS.md memory/EXECUTOR_NOW.md SERVER_WORKFLOW_V2.md
# 按任务读取相关技能，例如实验执行、绘图
cat .agents/skills/josim-experiment/SKILL.md .agents/skills/josim-viz/SKILL.md
V=tools/bvm_v2/v2
C=M207_T200
ID=20261222_161807_kUoj0h
"$V" verify "$C" "$ID"
```

每次科研任务前，本地 Codex 都要经 SSH 实际读取上述远端规则和适用技能。新增网表、配置、Git 输入提交、求解、机械 QA、绘图、登记与发布均在服务器完成，沿用 `tools/bvm_v2/v2`。SSH 不通时停止并说明，不回退到 WSL 仿真。
同一 Git 库的 `../JoSIM` 保持迁移基准 `8380c30b`，`../replay` 保持 M207 输入 `07137c10`。
`../bvm check` 只检查旧复现。不要在这两个旧工作树切换分支、套用新流程或修改旧结果。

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

Research Bridge 的 `lab.bvm.runs` 按所有者授权保留 M207_T200/20261222_161807_kUoj0h 和 SEQ207_0_450_207_T200/20261222_194643_ulOzKZ 的登记摘要。两端启用相同的 `bvm-published-r2` 策略时，授权生效后新登记的同系列 V2 server-local NORMAL 运行在机械 QA 通过、默认图集发布且摘要相符后自动纳入只读范围。先 list_roots，再 list_experiments 和 get_experiment_files。不要把工作目录、主机名或命令作为参数。配置用 get_experiment_config，摘要和 QA 用 get_experiment_result，日志用 get_experiment_logs。运行内 file 与含实验前缀的 path 要区分。

```json
{"root":"lab.bvm.runs","experiment":"M207_T200/20261222_161807_kUoj0h","file":"EVENT_INDEX.csv"}
```

先将 root 和下例 path 交给 get_waveform_info，再将返回的 version 加入 read_waveform：

```json
{"root":"lab.bvm.runs","path":"M207_T200/20261222_161807_kUoj0h/raw.csv","signals":["V(OUT_B0)","V(OUT_B1)","V(OUT_B2)","V(OUT_B3)","V(OUT_B4)","V(OUT_B5)","V(OUT_B6)","V(OUT_B7)","V(OUT_B8)","V(OUT_B9)"],"start":"2e-9","end":"2.06e-9","mode":"raw","max_points":40}
```

MCP 时间按 s，双端包含。按相同版本、信号和窗口传回 next_cursor 续页。一次最多 12 列、500 点、20,000 字节，先读小窗。
本根只提供 raw 模式。P(...) 保留 rad。三张派生表是平台去冗余后的电流轨迹，不能按行号跨表对齐。
来源、单位或授权不明时停止并说明缺口，不回退到 WSL。授权仅适用于已批准的配置、QA、过滤日志、原始和三张状态表的分窗查询。补图、写索引或仅完成登记不授予额外权限。两端 grant 的 exclude 可排除指定 CASE/RUN_ID，future_after_utc 设为 null 可关闭未来授权，enabled 设为 false 可停用本根。两端策略不一致时拒绝读取。该授权不包含求解、改写、打包或科学判读。

## 新实验只在另行授权后执行

普通服务器任务先冻结问题、指标、输入和证据要求。按 [实验合同](docs/EXPERIMENT_CONTRACT.md) 和 [流程](docs/research/EXPERIMENT_WORKFLOW_V1.md) 明确风险级别。
目前服务器执行器仅支持当前系列的 R3 NORMAL、12 路 PWL 驱动、已登记的四类默认图、完整哈希及共用 `run_full_state.sh`。新用例必须在预检文件分别写明
`experiment_risk_level: NORMAL`、`delivery: server-local`、`authorized_case: 实际用例名`，且执行前已明确授权。
预检还须包含合同声明、精确求解范围、时间网格与允许间隔、探针、方向、0/1 对照和必要容差。不得为跳过旧合同而给历史用例补标。
其他系列、正式任务或特殊检查用各自的冻结协议。

```bash
# 仅用于将来已批准并提交输入的新用例；先核对完整提交号。
"$V" check NEW_CASE INPUT_COMMIT
# 获得该次求解授权后才运行，禁止作为连通性测试。
"$V" run NEW_CASE INPUT_COMMIT
```

执行器单核低优先级，一次只处理一个新用例。先预检和锁定输入，使用原 JoSIM 与服务器私有运行库，再核验实际 raw、驱动、探针和网格，调用旧绘图脚本并检查图形与原数据，登记、回读、写可迁移索引、只发布查看副本，然后停止。
运行路径为当前系列下的 `CASE/results/RUN_ID/`，本机登记、QA 和展示在工作树外的 `../v2-store/`。
每个 case 与输入提交只允许一个启动记录。任何失败都保留已有产物。若已有有效 raw，修复后处理并只对该 raw 复核，不能删除记录再跑。

## 登记、归档和版本

- `"$V" index "$C" "$ID"` 输出可提交的索引，核对 `research/run-index/CASE/RUN_ID.json`。只提交授权的源码、输入、配置、探针、项目规范和小型摘要；用 git diff --cached 复查，不做全目录添加。
- 完整 raw、日志、HTML、Plotly、临时文件、运行库、Python 和 ZIP 留在服务器。默认不打包、不上传 Drive、不下载、不推送。
- 正式基线、对外交付、迁移、长期归档、获准接口无法交付证据或明确导出时才按需归档。`"$V" archive "$C" "$ID" LABEL` 仅预览。加 `--write` 才写入 `../v2-store/archives/CASE/RUN_ID/LABEL/` 并逐成员回读、复算哈希、生成包外 PACKAGE_QA。Git 默认只提交经审核的索引、相对路径和摘要。它不推送或对外发送；正式冻结还需合同要求的独立审核及提交。不要重用标签或改写旧包。
- Git 远端 origin 为原仓库，完整提交图与稀疏文件检出分开看。缺少的历史大对象需从 WSL 或经批准的 GitHub 通道获取。服务器直连 GitHub 尚待网络核实。日常只在服务器本地分支提交。仅当用户明确要求同步时才通过 WSL 中转，并另行确认推送范围。

**工程 QA、原始波形观测、科学解释、物理验收和正式冻结相互独立。** 新实验及未批准的混合序列不因本指南而自动获得授权。
