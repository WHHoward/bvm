# BVM A4 · 运行与数据索引

六项定向实验按序各求解一次。基准为 [A3_S2_SEQ1107_990_1107](https://github.com/WHHoward/bvm/commit/2a270c65b14434ece41d20b19d36b8b03f438d05)。保持 1780 JJ 双 Local 输出核、324 路探针和 0.01 ps 步长。这里只记录本批 4×4 双 Local 用例，不合并其他 4×7 预装阵列或 4×4 直接输入阵列的成本或时延。

[机器可读清单](runs.json)给出每组输入和索引提交、SHA-256、大小、源时刻、图组及机械 QA。点击用例查看冻结目录中的 `PREDICTION.json`、`EVENT_INDEX.csv`、`WRITE_INDEX.csv`、`PROBE_MAP.csv` 与 `PLOT_GROUPS.json`。S3 单独记录计算链、结果寄存器与归约器的归属。DONE 和 SAMPLE 可各涉及两种资源，同源记录不代表重复施加脉冲。

| 用例 | 运行记录 | 输入提交 | 默认页面 | raw 字节 | 机械 QA |
|---|---|---|---:|---:|---|
| [A4_LONG9_S0_SEQ1026_990_1026](../../../test/exploration/bvm-sfq-cim/manual/a2_dot8_v1/A4_LONG9_S0_SEQ1026_990_1026/) | [20261224_101612_WtUG0C](../A4_LONG9_S0_SEQ1026_990_1026/20261224_101612_WtUG0C.json) | [7148d60d](https://github.com/WHHoward/bvm/commit/7148d60d5abf318d84c1106b1301f1a918858365) | 6 | 3572570337 | PASS |
| [A4_LONG9_S2_SEQ1026_990_1026](../../../test/exploration/bvm-sfq-cim/manual/a2_dot8_v1/A4_LONG9_S2_SEQ1026_990_1026/) | [20261224_102529_SLMa6M](../A4_LONG9_S2_SEQ1026_990_1026/20261224_102529_SLMa6M.json) | [cb5615ce](https://github.com/WHHoward/bvm/commit/cb5615cea8e84aff8ba5264ed3898350bbf15bf3) | 6 | 2624797032 | PASS |
| [A4_S3_SEQ1107_990_1107](../../../test/exploration/bvm-sfq-cim/manual/a2_dot8_v1/A4_S3_SEQ1107_990_1107/) | [20261224_103218_kZNk83](../A4_S3_SEQ1107_990_1107/20261224_103218_kZNk83.json) | [c8144aad](https://github.com/WHHoward/bvm/commit/c8144aadebdcdfdd1e3f00d606876f48d78c6092) | 6 | 2623430141 | PASS |
| [A4_MASK16_S2_SEQ218_268_526_455](../../../test/exploration/bvm-sfq-cim/manual/a2_dot8_v1/A4_MASK16_S2_SEQ218_268_526_455/) | [20261224_103948_fMdmSk](../A4_MASK16_S2_SEQ218_268_526_455/20261224_103948_fMdmSk.json) | [063d29ad](https://github.com/WHHoward/bvm/commit/063d29ad6f8f880aa15239b86c48b6d6bfed785a) | 7 | 3288037482 | PASS |
| [A4_LONG10_S2_SEQ1024_1200_0](../../../test/exploration/bvm-sfq-cim/manual/a2_dot8_v1/A4_LONG10_S2_SEQ1024_1200_0/) | [20261224_104811_zd1FN7](../A4_LONG10_S2_SEQ1024_1200_0/20261224_104811_zd1FN7.json) | [a10108ea](https://github.com/WHHoward/bvm/commit/a10108eab1b646d4f1d4d0213af6dfdbf90bcf21) | 6 | 2623997748 | PASS |
| [A4_ZERO_WEIGHT_S2_SEQ0_0](../../../test/exploration/bvm-sfq-cim/manual/a2_dot8_v1/A4_ZERO_WEIGHT_S2_SEQ0_0/) | [20261224_105519_LrDuFi](../A4_ZERO_WEIGHT_S2_SEQ0_0/20261224_105519_LrDuFi.json) | [5b1581e1](https://github.com/WHHoward/bvm/commit/5b1581e188a0ce697f745a9b977da784e6e57f36) | 5 | 1973029874 | PASS |

原始和派生波形、图页只保存在服务器。图集按运行 ID 查阅，Research Bridge 使用 `lab.bvm.runs`，仅按完整 case/run ID 与登记摘要只读开放。raw 首行是表头，信号方向和单位见各自的探针表。每个运行均保留模式、窗口、原始文件摘要和实际时间范围。图集中的补图不替代默认组。

## 保留材料及边界

按执行中更新的要求，后续只保留采集、机械 QA 和发布，不进行科学判读。前三组已启动的流程保留预设的紧凑记录，后三组采用仅记录模式。所有科学复核状态均为 PENDING。机械 QA 只检查工程有效性。

- [A4_LONG9_S0_SEQ1026_990_1026](A4_LONG9_S0_SEQ1026_990_1026/) · [局部定位](A4_LONG9_S0_SEQ1026_990_1026/transitions.json)
- [A4_LONG9_S2_SEQ1026_990_1026](A4_LONG9_S2_SEQ1026_990_1026/) · [局部定位](A4_LONG9_S2_SEQ1026_990_1026/transitions.json)
- [A4_S3_SEQ1107_990_1107](A4_S3_SEQ1107_990_1107/)

[既有 LONG9 配对记录](long9_comparison.json) · [独立历史对照](control_reference.json) · [已有局部记录范围](transition_scope.json) · [冻结的信号规则](../../../tools/bvm_v2/a4_rules.json) · [参照表](../../../tools/bvm_v2/a4_reference.json)

已有记录中的电压窗按原始时间列做有符号梯形积分，电流窗保留逐位最小值、中位数和最大值。窗口为左闭右开，时间为 ps，数据行号从表头之后第 1 行开始。活动段仅表示连续过阈值区域。单个节点面积、过阈值段、初筛标记均不能证明传输事件数或失效原因。逐格 QB 和同结相位证据没有对应探针。科学审计留给用户和 ChatGPT。
