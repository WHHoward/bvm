# JoSIM Codex 项目角色

主会话与未指定角色的子任务使用 [.codex/config.toml](../config.toml) 的默认值。
各角色的模型与推理强度以同目录的 TOML 为准。按职责选择角色；模型名不授予实验、写入或科学裁决权。

| 角色 | 职责 |
|---|---|
| 主会话 | 编排用户授权的任务、检查范围、按规定停止 |
| josim_scout | 只读定位文件、符号、测试与所有权 |
| josim_explorer | 只读跟踪执行路径、数据流与依赖 |
| josim_docs_researcher | 只读核对版本、API、论文与仓库文档 |
| josim_tester | 仅运行授权的最小验证，保留测试产物限制；不能自行启动仿真 |
| josim_verifier | 只读验收与证据一致性检查 |
| josim_controller_review | 只读检查状态、历史、路线及控制器是否应升级 |
| josim_reviewer | 只读工程复核、调试与冲突证据检查 |
| josim_architect | 只读高风险架构、计量、路线、合同与最终审计复核 |

[项目规则](../../AGENTS.md)、[科研工作流](../../research/WORKFLOW.md) 和已签发合同的约束继续生效。
控制器的历史返回码仅用于协议兼容。旧冒烟测试原文保存在 [历史示例](../retired/)，不作为日常角色注册。
配置变更后开启新会话；已启动的对话不作为默认配置验证依据。
