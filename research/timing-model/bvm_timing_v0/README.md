# BVM-CIM 电路级事件时序模拟器 V0

用离散事件估计一次 COUNT 内理想计数、传播时刻和时序风险。仅用 Python 3.8+ 标准库，与 PIMsimulator 的架构级 bvm_sim 独立。它不求解结方程，不调用 JoSIM，不将风险阈值当作确定的丢脉冲规则。

## 运行

从仓库根目录进入本模块的上一级目录。每次选择全新输出目录。

```bash
cd research/timing-model
python3 -m bvm_timing_v0 simulate --config bvm_timing_v0/examples/ts07.json --out /tmp/bvm-manual
python3 -m bvm_timing_v0 replay --case TS07_LONG10_CARRY_DELAY1 --module B --count 800 --mode A --out /tmp/bvm-replay
python3 -m bvm_timing_v0 replay --case TS07_LONG10_CARRY_DELAY1 --module B --count 1880 --mode B --out /tmp/bvm-auto
python3 -m bvm_timing_v0 simulate --config bvm_timing_v0/examples/delay2.json --out /tmp/bvm-delay2
python3 -m bvm_timing_v0 validate --suite all --out /tmp/bvm-validation
python3 -m unittest bvm_timing_v0.test_v0
```

省略 --module 或 --count 可以按用例批量运行。可选验证集为 local、long9_long10 和 all。replay、validate 默认读取 [reference.json](reference.json) 的紧凑快照。lab 上加 `--data extraction_v0` 会读取历史表并按冻结网表复核实际路径。以 [01cb55a6](https://github.com/WHHoward/bvm/tree/01cb55a6a4ed0115e54c0706908f6f51c74333e9/research/timing-model/extraction_v0) 为依据。完整数据集与快照的验证文件已逐文件比对一致。

单次运行生成 summary.json、events.csv、collisions.csv、state_trace.csv。时间单位 ps，排程舍入到 0.000001 ps。JSON 中无事件为 null，不支持的推演返回 UNKNOWN。批量文件见 [results](results/)，原始波形不参与程序运行。

## 如何指定输入

- 复制 [ts07.json](examples/ts07.json)。weights 为 R0 到 R3 的四个 0–15 整数，也可用四行二进制数组，每行 **C0 到 C3**，C0 权重最低。row_mask 从左到右为 R0 到 R3。initial 为 COUNT 前状态，count_ps 为触发时刻。controls 为绝对源时刻，允许 read、shift、done、sample。
- 列内仅支持 4×4 J1221。column_sjtl 必须与表一致。每列把激活掩码和对应权重位取交集，按有效掩码查有序 CB 峰序列，禁止再次加上列内延迟。TS02、TS04 的独立外加链由 extra_sjtl 逐列指定，采用每级 1.8 ps 的显式外推。未经标定的其他列网络返回 UNKNOWN。
- carry_depths 依 B0→B1 起列出每段单结 sJTL 数。route 只接受参数文件列出的正整数。路由由 J11 至首级、N−1 个级间、末级至 CB 峰三项组成。式子不含接收端延迟。六级以外的路径标 EXTRAPOLATED。更换深度示例见 [delay2.json](examples/delay2.json)。
- 可用 injections 取代 weights。每项包含 bit、ps、branch 和可选 error_ps。Data、Carry、Shift 及独立支路名代表已经到达的 CB 峰。Direct 代表直连末级 sJTL.BJ1。pwl 输入按支路给出外部 PWL 时刻序列，参见 validation.py 的局部用例。replay_peaks 为每列实测 CB 峰绝对时刻，只用于回放。四种输入互斥。
- 可配 width 和初态。非十位时显式提供 carry_depths。十一位用 injections 将两个十位操作数各置位分别送入同位，参考 test_v0.py。T1 以模 2^width 累加，overflow_count 单列高位溢出，untruncated 保留全精度整数。A1 的实例连接读取自快照。这里只支持基本累加，不还原 A1 的全部驱动。
- 单元版本和负载见快照 runs、networks。cb_counts 来自实际 CB 实例，包括静默 Shift。CT12–14 直连激励但保留一个静默 CB。CT15 三 CB、CT16 双 CB 原接收负载、CT17 双 CB 被动负载分开指定。B0、Local 高位、Reducer 和局部 B2 按真实扇入与负载记录，当前缺同标记参数时明确使用 CT15 代理，不推断电气等效。

## 模型约定

参数来源、适用条件、历史范围和状态见 [parameters_v0.json](parameters_v0.json)。用 --parameters 指定独立副本。默认冻结值无自动拟合，未覆盖的掩码或必需参数返回 UNKNOWN。历史范围是描述性证据，特别是六级跨位统计，不是所有深度的约束。

同一时间先按事件入队编号打破平局。按到达次序用旧状态选择接收延迟，立即预记理想翻转，以此决定下一事件的接收状态。J1 时刻记录逻辑翻转标记，J11 由翻转前状态为 1 的输入产生。只有到达事件会影响后续排程，派生标记不重新入队计数。state_trace 按预记顺序列出，不代表物理完成顺序。前一 J1 尚未完成、完成顺序倒置和时间区间交叠单独标记。不会推迟、合并或删除输入。physical_result_prediction 一律保留 UNKNOWN，无风险提示也不能作为验收。

- mode 可取 nominal 或 interval。实测峰回放不追加列误差，自主列输出默认 ±3 ps。当前无额外 J1 独立误差预算。J11 展示 4.20–7.73 ps 历史范围。向下一位传播时以 CB 峰到下一 CB 峰的 ±4 ps **整跳**预算覆盖内部产生误差，不再重复加一次。propagation 可取 additive 逐跳累加，或 fixed 保留最大单项。区间为工程近似，未做相关性建模，不能作为统计置信区间或严格上界。
- 对每位所有到达对检查间隔。不同支路默认按 8 ps，附列 10 ps 余量。无主动 CB 用 5 ps，同主动 CB 只作提示并标 SAME_CB_UNCALIBRATED。最不利间隔截断至零。间隔小于阈值只触发风险。RISK_MATRIX 的 5、6、8、10 ps 敏感性统计只计跨支路，不把同支路未知项算作跨支路碰撞。
- 未激活位不生成状态转换。就绪估计为末次 J1 加 guard_ps（默认 5，可设 10），空窗取源时刻。STATE_READY_ESTIMATE 是工程标记。READ 余量从 0.30 mV 实际或预测引脚首达计算，未以 READ 源代替。清零、SHIFT、DONE、SAMPLE 仅记录从源至目标带的组合完成估计，并检查下一操作是否提前。它们不生成新的 COUNT 或改变本窗整数结果。DC/SFQ 参数供独立查询，未推断缺失的 DC/SFQ 到 jtl2 接口。

## 验证与局限

[验证报告](results/VALIDATION_REPORT.md) · [漏报](results/MISSES.csv) · [拓扑迁移](results/TRANSFER_SUMMARY.csv) · [最差偏差](results/WORST.csv)

1. [history.py](history.py) 复核权重位序、接收端和实际链深。build_lut 按列结构与掩码统计有序峰和相邻间隔的中位数、极值及 P05/P95。筛选要求有输入探针、区段数等于有效位数、净积分偏差不超过 0.2 Φ₀、时窗及顺序有效。保留排除原因。缺失掩码不补值。TS07 与 TS08 互测按整次运行隔离。联合表回代和相同输入族拓扑迁移不算独立盲测。
2. Mode A 输入仅有列峰、初态、时刻与拓扑。Mode B 用权重和激活自主生成列峰。两个模式的初态均为实测，控制源时刻来自计划。六窗起始已偏离理论。以本窗实际初态加位面和为 local_input 对照，完整序列标签为 sequence。误差按预测减历史。事件序列只有等长才按顺序比较，Carry 峰还要求同窗归一化积分与活动数一致。无探针或对应关系不清时留在 UNSUPPORTED_CASES，不以零误差代替。没有活动的空列表不增加误差样本。
3. CT12–17 采用各路源触发输入。相位跨带和电压主峰分组。CT15–17 的单路接收组合延迟另用各自实测 CB 主峰与同窗 J1 相减。CT14 的 84 个输入、42 次一级和 18 次二级进位用于有序端点核对。CT13 的重叠 PWL 仍以独立理想分量近似，无法复现驱动的实际整形。两个物理事件无法唯一配对时不估计单脉冲延迟。
4. ready_minus_band 只比较非全左删失窗口，包含暂定就绪余量。错误末态建立与匹配末态建立另列。最长进位的逐跳区间会很宽。未建模 CB 负载反馈、非单调丢计、脉冲变形、完整 D²FF 及多事务残留。任何结论仍需独立电路复核。
