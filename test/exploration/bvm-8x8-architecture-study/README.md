# BVM 8×8 无符号乘法架构预研究

【已由网表证实】研究起点为 `WHHoward/bvm` master `c9ad9c14adb46c8e57e6cd8136d1e0bc188a9506`，本地与GitHub远端一致；V9基线是 `../sfq_clock_two_read_v1/` 的真实模板和冻结闭包。现有V9平台与实验文件不在写入范围内。

【已由数学模型验证】四核并行、双核两槽复用、单核四槽复用，分别穷举全部65,536对8位无符号输入；在“每个4×4核提供精确理想结果、捕获/clear/valid完全正确”的【设计假设】下，均与独立`A*B`及独立bitwise ripple-add参考严格一致。总计196,608次架构求值，物理JoSIM求解0次。此处的数学正确性不表示现有V9已对全部输入实现这些理想结果。

| 关键结果 | 值 | 证据类别 |
|---|---|---|
| 单个完整V9核 BVM/BQ/T1/CB/DFF | 16 / 16 / 7 / 22 / 1 | 已由网表证实 |
| 单核 sJTL/jtl2/DCSFQ2/D0_JTL | 31 / 22 / 8 / 1 | 已由网表证实 |
| 单核活跃子电路实例/JJ | 124 / 356 | 已由网表证实 |
| 四个部分积 | 各0…225，8位 | 已由数学模型验证 |
| 交叉项P01+P10 | 0…450，9位 | 已由数学模型验证 |
| 主方案两行和 | 各0…3825，12位 | 已由数学模型验证 |
| 单核顺序累加tight位宽 | 8→12→13→16 | 已由数学模型验证 |
| 最大最终乘积 | 65025，16位 | 已由数学模型验证 |
| 四/双/单核读取槽数 | 1 / 2 / 4 | 已由数学模型验证（理想接口合同） |
| 可复用核部分JJ规模 四/双/单 | 1424 / 712 / 356 | 设计假设：完整复制已盘点核心，外围未计 |
| 新寄存器、SFQ加法网络、编码/时钟分配器件数 | UNKNOWN | 待物理验证，电路尚未设计 |
| 系统实际延迟、II、状态保持、功耗/面积 | UNKNOWN | 待物理验证 |

【设计假设】四核采用两个12位行和并行形成后16位归并；双核在两槽中形成两行和并复用12位算术单元；单核按P00/P01/P10/P11四槽、一次load加三次16位ACC相加。源PWL起点与内部有效时刻不同，80/68或90/78配置不提供8×8工作频率证明。

## 文档和可重算产物

- [V9_TOPOLOGY.md](V9_TOPOLOGY.md)：连接、位序、输出、时钟、冻结源、模板过时注释及准确计数。
- [ARCHITECTURES.md](ARCHITECTURES.md)：三种架构图、逐槽表、位宽、逻辑存储、资源和符号化延迟/II。
- [FOLLOWUP_PLAN.md](FOLLOWUP_PLAN.md)：先接口/恢复，再SFQ算术，再选择性集成的最小候选计划；本次不执行。
- [netlist_audit.json](netlist_audit.json)、[instance_inventory.csv](instance_inventory.csv)、[resource_comparison.csv](resource_comparison.csv)：网表来源/每个活跃实例及核心复制规模。
- [model_results.json](model_results.json)、[intermediate_widths.csv](intermediate_widths.csv)、[example_traces.json](example_traces.json)：完整穷举摘要、每个中间节点的最大值/位宽见证、代表输入逐槽轨迹。
- [REVIEW.md](REVIEW.md)、[verification.json](verification.json)：隐藏错误检查、假设边界和输入未变化记录。
- [PREFLIGHT.md](PREFLIGHT.md)、[study_scope.json](study_scope.json)：授权与写入边界。

复算（Python标准库，读旧文件；只在本目录写新结果）：

```bash
cd test/exploration/bvm-8x8-architecture-study
python3 -B verify_study.py
```

单独运行 `python3 -B netlist_audit.py` 或 `python3 -B behavior_model.py` 可分别重算计数和穷举；`python3 -B -m unittest -v test_models` 检查清零/slot/位宽边界。source audit允许新增文档commit后的HEAD，但要求受保护输入逐字节等于所记录的源commit。

【待物理验证】模型未表示JJ、模拟电流分配、脉冲碰撞、负载、clock skew、T1/DFF内部恢复、BVM存储状态或实际SFQ事件。所有原物理数据保持原身份，没有因模型通过而改为功能PASS。结论标签只使用“已由网表证实 / 已由数学模型验证 / 设计假设 / 待物理验证”。完成后停在用户架构审阅阶段。
