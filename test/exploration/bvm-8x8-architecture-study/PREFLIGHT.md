# BVM 8×8 architecture study — execution scope

This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

本工作为用户明确授权的只读网表审查、Python 整数行为建模和新设计文档；不是 physical-solve work unit。experiment_risk_level: NORMAL（架构研究范围登记，不授予物理求解）。

- 基准：WHHoward/bvm master `c9ad9c14adb46c8e57e6cd8136d1e0bc188a9506`；开始时本地 HEAD 与 `git ls-remote bvm refs/heads/master` 相同，工作树干净。
- 唯一写入范围：`test/exploration/bvm-8x8-architecture-study/`。
- 只读输入：V9 平台 README、USER_CASE.env、模板及 11 个冻结源、source_manifest.json、激励生成器和必要的已有 manifest/索引。历史 raw 不作科学分析。
- 授权：三种理想数字架构（4/2/1 核）各穷举 256×256 输入；统计模块和整数位宽；提出未来实验计划。
- 禁止：JoSIM（包括版本查询或可能触发 transient 的检查）、旧平台配置/源文件/raw 修改、物理参数搜索、旧目录清理、Drive 操作。
- 四类证据标签固定为：已由网表证实、已由数学模型验证、设计假设、待物理验证。
- 理想核心假设：每次调用正确实现 unsigned 4×4 并提供可捕获的完整八位字；不从历史 ARTIFACT_QA_PASS 推导这一假设。
- 数学验收：每架构 65,536 个结果严格等于独立 Python `A*B`；所有中间值在明确无符号位宽内，不以截断掩盖溢出；跨事务零输入清零及错误注入检查。
- 网表验收：模板/source closure SHA 匹配，实例与引脚可解析，计数来自激活行；未设计外围器件数记 UNKNOWN。
- 物理延迟、T1 状态恢复、跨轮隔离、输出捕获和 SFQ 加法网络均不在本次数学验收内。
- 本次不生成 raw 或物理 evidence ZIP；不提交/推送既有平台，不触发后续实验。
