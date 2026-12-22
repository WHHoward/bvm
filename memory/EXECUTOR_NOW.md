# BVM 服务器执行入口

在 Windows 本地运行 Codex，通过 SSH 别名 `wenhao` 进入服务器 `active`。核对目录、Git 状态和 HEAD，读取 [AGENTS.md](../AGENTS.md)、本页、[服务器工作流 V2](../SERVER_WORKFLOW_V2.md) 与任务适用的技能和合同。SSH 不通时停止。

- **执行**　只通过 `tools/bvm_v2/v2` 执行用户明确授权的用例。预检、冻结、求解、机械 QA、必要图形、登记与发布完成后停止。有效 raw 保留，修复后处理时不得重求解。
- **查阅**　[运行索引](../research/README.md) 记录输入提交和运行 ID。桌面「BVM 实验图集」按需看图。只读查询不触发新求解、重画或导出。
- **授权**　Research Bridge 依照两端一致的 `bvm-published-r2` 策略读取。符合条件的同系列新运行完成登记、机械 QA 和默认图集发布后纳入只读范围。以 `list_experiments` 实际返回为准。科学解释须单独授权。
- **版本**　日常只在服务器提交。未经明确授权，不同步 WSL，不推送 GitHub，不下载或上传实验产物。

## 已登记的服务器运行

[当前系列](BVM_CURRENT_CONTEXT.md) 为 747 JJ 的 4×4 BVM、十位 T1、D²FF 和结果 DFF。
M207_T200 复现和 SEQ207_0_450_207_T200 四笔连续仿真均已完成，机械 QA 通过，物理判读 PENDING。
旧任务清单中关于四笔实验尚未执行、仅 M207 获准读取的文字是当时的记录。后续研究问题和下一步由用户与 ChatGPT 决定。
