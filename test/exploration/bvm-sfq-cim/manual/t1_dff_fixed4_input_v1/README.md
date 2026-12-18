# 十位 T1 + 普通 DFF · 四路固定输入 V1

[22 组运行和重画命令](RUN_INDEX.csv) · [校准及竞争时刻](ARRIVAL_TIMES.csv) · [本地窗口图清单](HTML_INDEX.csv) · [预登记](CASE_PLAN.json)

基底 `8f65c2788fa9ef0874b6f6e69d64ffff23fdc3fe`，沿用 [十位 N0](../t1_dff_shift_counter_10b_v1/N0/deck.cir) 的电路和七份依赖。没有外接 BVM、D2FF、复位或附加结果帧。各例独立启动，最后保留 T1 状态。理论值与事件时刻供人工判读。

## 入口与观察点

每个输入均由 1.2 mV、1/2/1 ps 正脉冲经串联 2 Ω、dcsfq2 和一只 jtl2 驱动。B0 保留原连接，另三路各在 jtl2 后串接独立 CB。下表节点按 `V(节点名)` 观察。IN 与 LINK 为实际中间节点，不额外采集。

| 权值 | 源探针 | 驱动路径 | 外部 CB 前 | 进位 CB 前 | T1 实际 I 端 |
|---|---|---|---|---|---|
| +1 | RAW_COUNT | IN_COUNT → LINK_COUNT → T1 | 无 | 无 | T1_I_B0 |
| +2 | RAW_EXT_B1 | EXT_IN_B1 → EXT_LINK_B1 → EXT_MID_B1 → XCB_EXT_B1 | EXT_MID_B1 | CARRY_MID_B1 | T1_I_B1 |
| +4 | RAW_EXT_B2 | EXT_IN_B2 → EXT_LINK_B2 → EXT_MID_B2 → XCB_EXT_B2 | EXT_MID_B2 | CARRY_MID_B2 | T1_I_B2 |
| +8 | RAW_EXT_B3 | EXT_IN_B3 → EXT_LINK_B3 → EXT_MID_B3 → XCB_EXT_B3 | EXT_MID_B3 | CARRY_MID_B3 | T1_I_B3 |

B1～B3 的各个 I 端同时接 XCB_EXT、XCB_CARRY、XCB_SHIFT 三个 CB 输出。未选支路始终连接。低位 C 经 5 级 sJTL 和 CB 到高一位，低位 DFF.q 经 jtl2 和 CB 回填。每位 S 经 jtl2 接 DFF.a。十套 READ 与十套 SHIFT 驱动独立同拍。D9.q 和 B9.C 仍为独立的 SERIAL_OUT 和 ARITH_OVF，保留原缓冲和 12 Ω 终端。T1 三路偏置各为 1.8 mV，10 ps 建立。L9 和 L3 分别为 T1 和 DFF 的内部电流探针，端点见各例 PROBE_MAP.csv。

## 用例与时间

- A0～A3 在 200、400 ps 各向对应入口发一枚。A4 按 B0→B3 各一枚，A5 重复四轮，间隔 200 ps。无 READ 或 SHIFT。
- K1～K3 及对应 B1～B3 先向 B0 发 1、3、7 枚构造预态。K 的 C 例只触发 B0 测试源，E 例只触发目标入口。基准测试时刻为末次构造后 600 ps。每例保留末次测试之后至少 410 ps。
- B 的 early、near、late 分别登记目标 Δt 为 −40、0、+40 ps。外部源起点 = B0 测试源起点 + carry 校准延迟 − 外部校准延迟 + 目标 Δt。按 0.01 ps 网格设置。
- 到达标记取两支路各自测试源起点起 150 ps 内（左闭右开）CB 前节点对地电压最大值的首个实存样点。延迟相对本支路测试源，实测 Δt 为外部峰时减 carry 峰时。表中同时列出峰值及零基样点号。未触发支路留空。该标记只供定位，不判定 SFQ 存在或计数。
- P 的 P3～P0 在 200、1000、1800、2600 ps 依次从 B0～B3 输入，前三次各等 400 ps 后 READ，再等 200 ps SHIFT。理论部分结果 1、4、12、32，对应 W=(1,2,4,8)、X=(8,4,2,1)。只有三对读移，无末次清空。
- EVENT_INDEX.csv 用 B9→B0、D9→D0 记录数学状态。检查窗为下一事件或终点前 60 至 10 ps。竞争双输入只在两枚都触发后登记合计期望，不在两枚之间假定已经稳定。所有延迟均为本轮调度或采样参考。

## 手动使用

从本实验目录执行。只重画不调用 JoSIM。窗口用绝对 ps，左闭右开。省略 --page 绘制九页，也可重复传入 --page。各例结果目录有唯一 ID，RUN_INDEX.csv 的 redraw_command 可直接复制。

```bash
bash run.sh --html-only B1_near/results/20261218_120255_9g8L57 --page res_t1_state.html --time-start-ps 680 --time-end-ps 1227
```

新运行可在单例目录中手改 deck.cir、stimulus.inc 后执行 `bash run.sh` 或 `bash run.sh --html`。sources_work 和 run.sh 由各例共享。更改输入时应同步事件及绘图说明，脚本不回填网表。历史登记绑定首批实际输入。每次绘图建立新 plots_* 目录。保留同目录的 plotly.min.js 供离线打开。总览列四个外部源，校准及竞争例还列目标两支路 CB 前节点与 T1 实际 I 端。八个功能页各自按低到高排列完整十位。事件线是源触发时刻。窗口内全采样，raw.csv 始终保留全程。

## 本地结果

| 用例 | 绝对窗口 ps | 四路源 | 状态 | 传输 | 原始数据 |
|---|---|---|---|---|---|
|A3|[100, 810)|[总览](A3/results/20261218_115946_Z0V7ny/plots_bdkd7nzj/res.html)|[T1](A3/results/20261218_115946_Z0V7ny/plots_bdkd7nzj/res_t1_state.html) · [DFF](A3/results/20261218_115946_Z0V7ny/plots_bdkd7nzj/res_dff_state.html)|[I 端](A3/results/20261218_115946_Z0V7ny/plots_bdkd7nzj/res_t1_input.html) · [进位](A3/results/20261218_115946_Z0V7ny/plots_bdkd7nzj/res_t1_carry.html)|[CSV](A3/results/20261218_115946_Z0V7ny/raw.csv) · [事件](A3/EVENT_INDEX.csv)|
|B1_early|[656, 1210)|[总览](B1_early/results/20261218_120255_UiYgKD/plots_or0a_xtj/res.html)|[T1](B1_early/results/20261218_120255_UiYgKD/plots_or0a_xtj/res_t1_state.html) · [DFF](B1_early/results/20261218_120255_UiYgKD/plots_or0a_xtj/res_dff_state.html)|[I 端](B1_early/results/20261218_120255_UiYgKD/plots_or0a_xtj/res_t1_input.html) · [进位](B1_early/results/20261218_120255_UiYgKD/plots_or0a_xtj/res_t1_carry.html)|[CSV](B1_early/results/20261218_120255_UiYgKD/raw.csv) · [事件](B1_early/EVENT_INDEX.csv)|
|B1_near|[680, 1227)|[总览](B1_near/results/20261218_120255_9g8L57/plots_4hy3ija6/res.html)|[T1](B1_near/results/20261218_120255_9g8L57/plots_4hy3ija6/res_t1_state.html) · [DFF](B1_near/results/20261218_120255_9g8L57/plots_4hy3ija6/res_dff_state.html)|[I 端](B1_near/results/20261218_120255_9g8L57/plots_4hy3ija6/res_t1_input.html) · [进位](B1_near/results/20261218_120255_9g8L57/plots_4hy3ija6/res_t1_carry.html)|[CSV](B1_near/results/20261218_120255_9g8L57/raw.csv) · [事件](B1_near/EVENT_INDEX.csv)|
|B1_late|[680, 1267)|[总览](B1_late/results/20261218_120313_79kDh7/plots_8to0x5cw/res.html)|[T1](B1_late/results/20261218_120313_79kDh7/plots_8to0x5cw/res_t1_state.html) · [DFF](B1_late/results/20261218_120313_79kDh7/plots_8to0x5cw/res_dff_state.html)|[I 端](B1_late/results/20261218_120313_79kDh7/plots_8to0x5cw/res_t1_input.html) · [进位](B1_late/results/20261218_120313_79kDh7/plots_8to0x5cw/res_t1_carry.html)|[CSV](B1_late/results/20261218_120313_79kDh7/raw.csv) · [事件](B1_late/EVENT_INDEX.csv)|
|P|[100, 3010)|[总览](P/results/20261218_120506_mnp5o6/plots_v0ew2gfk/res.html)|[T1](P/results/20261218_120506_mnp5o6/plots_v0ew2gfk/res_t1_state.html) · [DFF](P/results/20261218_120506_mnp5o6/plots_v0ew2gfk/res_dff_state.html)|[I 端](P/results/20261218_120506_mnp5o6/plots_v0ew2gfk/res_t1_input.html) · [进位](P/results/20261218_120506_mnp5o6/plots_v0ew2gfk/res_t1_carry.html)|[CSV](P/results/20261218_120506_mnp5o6/raw.csv) · [事件](P/EVENT_INDEX.csv)|

原始数据包位于 BVM_Backages/BVM_SFQ_CIM/E5_Accumulation/T1_DFF_Fixed4_Input_v1。每个 ZIP 只含 raw.csv。22 次求解正常退出，机械核对包括源时刻、输入哈希、95 列、时间递增和有限值。保留原采样间隔，逐例见 evidence 下的 run_qa.json。未做波形功能判定。
