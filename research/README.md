# BVM 服务器运行索引

当前实验从 [服务器工作流 V2](../SERVER_WORKFLOW_V2.md) 进入。[run-index](run-index/) 按实验名和运行 ID 保存轻量 JSON 索引。输入提交见 `git_input_commit`，运行数据由服务器证据登记绑定，Git 只记录位置和摘要。

| 实验 | 运行 ID | 输入提交 | 机械 QA | 物理判读 |
| --- | --- | --- | --- | --- |
| SEQ207_0_450_207_T200 | [20261222_194643_ulOzKZ](run-index/SEQ207_0_450_207_T200/20261222_194643_ulOzKZ.json) | `a2ed3394` | PASS | PENDING |
| M207_T200 | [20261222_161807_kUoj0h](run-index/M207_T200/20261222_161807_kUoj0h.json) | `07137c10` | PASS | PENDING |

在 Windows 桌面「BVM 实验图集」搜索运行 ID。Research Bridge 的 `lab.bvm.runs` 以实际授权列表为准。索引中的 `separate grant required` 表示访问权由独立策略管理，索引本身不授予或撤销权限。

## 历史协作协议

服务器 `active` 采用稀疏检出。旧的 Codex、Claude 和 Copilot 分工、邮箱及任务档案保留原 Git 路径，日常 V2 工作无需加载。核对历史合同时按相应提交读取，遵守该次合同的冻结要求。可在服务器工作树中只读查看。

```bash
git show HEAD:research/WORKFLOW.md
git show HEAD:research/CLAUDE_EXECUTOR.md
git show HEAD:research/WORKFLOW-lite.md
git show HEAD:research/WORKFLOW-lite-consensus.md
git show HEAD:research/mailbox/README.md
```

显式委派才使用 `josim-handoff`。如历史文件未在服务器缓存，报告缺失路径，未经授权不额外拉取。原有协议、历史任务及其审计结论保持不变。
