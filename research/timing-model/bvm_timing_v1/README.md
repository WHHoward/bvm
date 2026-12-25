# BVM-CIM 时序 V1 · 候选参数

[评估计划](PLAN.md) · [验证报告](results/VALIDATION_REPORT.md) · [候选值](results/parameters_v1_candidate.json) · [样本统计](results/PARAMETER_CANDIDATES.csv) · [逐项对照](results/V0_V1_COMPARISON.csv) · [漏报](results/MISSES.csv)

基于 b40add4a 的 V0 队列和 01cb55a6 的历史时序表。只做参数标定与事件时序验证。未改 V0 默认值。所有模型推演均保留理想整数事件，physical_result_prediction 为 UNKNOWN。以下取值均待人工复核。

## 使用

在仓库的 research/timing-model 目录下运行。Python 3.8+，无额外依赖。每次选择新的输出目录。

```bash
python3 -B -m unittest bvm_timing_v0.test_v0 bvm_timing_v1.test_v1
python3 -B -m bvm_timing_v1 --case TS07_LONG10_CARRY_DELAY1 --module B --start 1880 --mode B --model replay_V1 --policy U2 --out /tmp/ts07-v1
python3 -B -m bvm_timing_v1.validation --out /tmp/timing-v1-evaluation
```

单窗回放和自主推演可直接使用仓库中的紧凑输入。重新标定需要 lab 上的 extraction_v0 完整表。若需切换候选，使用 --results 指向同一次生成的参数和区间文件。--model 必须显式指定，名称见参数文件 models，例如 conditional_LONG9_to_LONG10_V1、strict_LONG10_to_LONG9_V1。--mode A 回放列峰，B 从权重和激活预测。严格组只用 B。--policy 可选 nominal、U0、U1、U2。事件表的 time_earliest_ps 和 time_latest_ps 保留逐跳预算，policy_lo 和 policy_hi 给出所选端点区间。无可用掩码会返回 UNKNOWN。

## 标定口径

- LOAD_MAP 从冻结器件版本、扇入、SUM 接收、Carry 路由与实际连接构造。两个 Local 均为 1、3、3、3、2、2、2、2、2、2 个 CB。静默 Shift 仍计负载。CT 和 Reducer 仅作独立对照。高位、Reducer、B0 未测的 J1 及全阵列 J11 保留代理。
- 先按实测本位初态与有序到达推导触发进位的序号，要求输入数与面积相容。有 J1 探针时核对同结相位和对应顺序。多候选端口独立排除，缺中间端点时允许只用闭合的组合。控制窗 Shift 只作独立诊断。详情见 CALIBRATION_EVENTS、SHIFT_DIAGNOSTIC 和 CT_ROUTE_DIAGNOSTIC。
- 路由基项 R(N) = 2.3 + 1.8 × (N−1) + 1.6 ps。B0 直接预测下一位 CB 峰，时刻为触发输入峰加 B0_combo 加 R(N)。B1 和 B2 向下一位传播时用当前 J1 加 low_combo 加 R(N)。组合系数是从实测时差减去 R(N) 后的中位数，不能解释为器件固有延迟。队列中的代理 J11 只保留父链，未再次累加。接收系数 rx 按实际接收前的理想状态和支路选择。统计层级按 PLAN.md，组内不足回退同类更宽分组或 V0。没有用失效标签决定接收或反推器件参数。
- 误差为预测减观测，残差反向。ERROR_COMPONENTS 仅用父事件可对齐的子集。全部可比峰按相同位、支路、有序序号配对，数量不符或面积不可靠时无单值时差。跨支路有符号差为 Carry 减 Data，同支路按时间顺序取后者减前者。跨零区间保留顺序不确定性。所有同主动支路仍未标定，不能以筛查结果认定安全。
- U0 为逐跳加法，U1 取最大单项。U2 使用训练残差最小与最大值并纳入零。到达优先按位和父链跳数分组，间隔按支路对和位分组，必要时回退。长链只按末次 J1 的父链分组，状态带残差相对末次 J1，READ 工程余量再加 5 ps。BAND_COVERAGE 分开给出未加保护、已加保护和只检查上界的覆盖率。未触发位和全程不离带窗口不充作精确完成时刻。U2 的时间范围不是误差上界。READ 余量用引脚 0.30 mV，区间取 20.35 ps 下端。
- 全部时间以 ps 为单位。标准差为总体标准差，分位数为有序样本间线性取值。跨输入族条件对照固定联合 LUT。严格对照只在训练侧按实际列路径构造 LUT 和本轮候选、残差。两侧共享 V0 冻结的器件代理和电路定义。它们已有历史依据，不能称为独立器件级盲测。严格组 V0 同样换成训练侧 LUT 以隔离传播差异。
- COUNT_COMPARISON 中 local_target 采用本次实测初态，sequence_target 来自原计划。unknown 非空的行不计成功或漏报。U2_pairs 中 D 和 C 的序号从 0 开始。RISK_MATRIX 每行计整个窗口，跨支路最小可能间隔严格小于门限时标记。READ 提示独立统计。最长时间方案对照含保护余量，最慢窗口允许并列。

## 结果位置

完整文件在 lab 的 active/research/timing-model/bvm_timing_v1/results/。FILES.csv 列出其余文件的字节数和摘要。服务器保留五份较大的逐事件表 CALIBRATION_EVENTS、DELAY_DECOMPOSITION、RESIDUAL_EVENTS、GAP_ERROR_EVENTS、UNSUPPORTED_CASES。仓库保留脚本、参数、COUNT 和位级表、关键窗口父链、分组与汇总。EVIDENCE 和 DATA_SPLIT_MANIFEST 关联版本、输入提交、运行 ID 及 raw 摘要。没有重新读取或发布原始波形。
