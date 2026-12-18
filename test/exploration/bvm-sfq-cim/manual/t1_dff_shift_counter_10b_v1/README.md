# E5 · 十位 T1 与普通 DFF 移位计数器 V1

[三位原型](../t1_dff_shift_counter_v1/README.md) · [数学计划](CASE_PLAN.json) · [探针](PLANNED_PROBES.csv) · [九页分组](PLOT_GROUPS.json) · [运行与哈希](RUN_INDEX.csv) · [十位功能图大小与哈希](FUNCTIONAL_HTML_INDEX.csv) · [历史分半图索引](CLASSIC_HTML_INDEX.csv) · [首版 WebGL 图索引](HTML_INDEX.csv)

[直接查看 N0～N4 十位功能图](#本批运行)

## 手动运行

从本目录选择一条命令。每次求解创建独立的 `results/<run_id>/`。以下重画示例只读 N2 已有 CSV。

```bash
(cd N1 && bash run.sh)                         # 仅求解
(cd N1 && bash run.sh --html)                  # 求解并生成九张经典图
(cd N2 && bash run.sh --html-only results/20261218_103503_t1xVof --plot-groups ../PLOT_GROUPS.json)
bash run.sh --all                             # 顺序新运行 N0 至 N4，逐例出图
```

各例直接使用编辑后的 deck.cir、stimulus.inc 和 sources_work。调整激励时同步维护 EVENT_INDEX.csv，调整探针时同步维护 PROBE_MAP.csv 和 PLOT_GROUPS.json。运行脚本不重建输入。输入计划中的 simulation_executed=false 保留任务包原义，实际执行记录见 RUN_INDEX.csv。首次登记仅适用于所列的运行与输入提交。

正常出图和重画共用 run.sh 的 make_html。重画从所选运行读取 raw.csv、EVENT_INDEX.csv 和 PROBE_MAP.csv。省略 `--plot-groups` 时沿用该运行的原分组。显式传入 JSON 时只替换页面分组，在新的 `plots_*` 目录中保存实际 PLOT_GROUPS.json，并从原探针表仅更新 html_pages。历史 CASE_MANIFEST 与 QA 继续描述首次运行。图题中的 expected 从该次事件表的 result SHIFT 时隙取得。图与 CSV 保存在本地。旧三位结果用原三位入口重画。

## 连接与刺激

基底 `9cf5d236126b468c4c76c48321794ede9de1f3b7`，三位输入 `41b841d1d8216a3d00cf3aadd4b51b3f78659f20`。七份依赖来自三位 S4 的 sources_work，复制时按 Git 字节核验。普通 THmitll_DFF 保留内部电流偏置，T1 三路偏置各自从 0 到 10 ps 升至 1.8 mV。COUNT 只驱动 B0。十路 READ 分别驱动 T1.CLK，十路 SHIFT 分别驱动 DFF.clk。全部源使用 1.2 mV、1/2/1 ps、2 Ω 串联电阻、dcsfq2 和 jtl2。

每位 SUM 经一只 jtl2 接本位 DFF.a，无并联测试终端。低九位 C 经五只 sJTL 和 CB，低九位 q 经一只 jtl2 和独立 CB，在下一位 T1.I 汇合。D9.q 为 SERIAL_OUT，经一只 jtl2 接 SERIAL_LOAD。B9.C 为 ARITH_OVF，经两只 jtl2 接 OVF_OUT。两路负载各 12 Ω。无回绕、共用时钟树或 BVMQB。

## 事件与图

触发从 200 ps 开始，间隔 200 ps。N2 在 5200 ps、N3 在 5800 ps 发出末次 COUNT，分别于 5600 和 6200 ps 再 READ。仅这两处间隔 400 ps。末事件尾段 210 ps。时序是预设调度。各事件窗按源时刻左闭右开。图上刻度单位为 ps、mV、µA，CSV 仍为 s、V、A。标记表示源触发，实际端口另有波形。construct 为构造，F1/F2 为结果帧号，b9 至 b0 为位号。每帧读取严格十对 READ、SHIFT，结果槽取 SHIFT，包括期望为零的时隙。

| 用例 | 操作 | COUNT 数 | 理论帧（MSB 优先） |
|---|---|---:|---|
| [N0](N0/EVENT_INDEX.csv) | 空链读出 | 0 | 0000000000 |
| [N1](N1/EVENT_INDEX.csv) | COUNT 1 后直接读出 | 1 | 0000000001 |
| [N2](N2/EVENT_INDEX.csv) | 移位加一构造 511，再加 1 | 10 | 1000000000 |
| [N3](N3/EVENT_INDEX.csv) | 移位加一构造 1023，再加 1 | 11 | 0000000000，理论算术溢出 1 次 |
| [N4](N4/EVENT_INDEX.csv) | COUNT 5，读出，COUNT 2，读出。无额外复位 | 7 | 0000000101 / 0000000010 |

## 本批运行

每个用例九页共用同一份完整 raw.csv。点下表直接打开本地经典 SVG 波形。页内框选可同步放大，双击还原。详细页从上到下为 B0/D0 到 B9/D9，读出位序仍是 b9 到 b0。

| 波形 | N0 | N1 | N2 | N3 | N4 |
|---|---|---|---|---|---|
| 总览 | [N0](N0/results/20261218_103219_W9t77k/plots_AIZB1H/res.html) | [N1](N1/results/20261218_103338_mpXGgD/plots_zZUL4M/res.html) | [N2](N2/results/20261218_103503_t1xVof/plots_BRcjZi/res.html) | [N3](N3/results/20261218_103836_nn8nuh/plots_tE4MN4/res.html) | [N4](N4/results/20261218_104154_8k5B7c/plots_WFgmEQ/res.html) |
| T1 存储状态 | [N0](N0/results/20261218_103219_W9t77k/plots_AIZB1H/res_t1_state.html) | [N1](N1/results/20261218_103338_mpXGgD/plots_zZUL4M/res_t1_state.html) | [N2](N2/results/20261218_103503_t1xVof/plots_BRcjZi/res_t1_state.html) | [N3](N3/results/20261218_103836_nn8nuh/plots_tE4MN4/res_t1_state.html) | [N4](N4/results/20261218_104154_8k5B7c/plots_WFgmEQ/res_t1_state.html) |
| DFF 存储状态 | [N0](N0/results/20261218_103219_W9t77k/plots_AIZB1H/res_dff_state.html) | [N1](N1/results/20261218_103338_mpXGgD/plots_zZUL4M/res_dff_state.html) | [N2](N2/results/20261218_103503_t1xVof/plots_BRcjZi/res_dff_state.html) | [N3](N3/results/20261218_103836_nn8nuh/plots_tE4MN4/res_dff_state.html) | [N4](N4/results/20261218_104154_8k5B7c/plots_WFgmEQ/res_dff_state.html) |
| T1 实际输入 | [N0](N0/results/20261218_103219_W9t77k/plots_AIZB1H/res_t1_input.html) | [N1](N1/results/20261218_103338_mpXGgD/plots_zZUL4M/res_t1_input.html) | [N2](N2/results/20261218_103503_t1xVof/plots_BRcjZi/res_t1_input.html) | [N3](N3/results/20261218_103836_nn8nuh/plots_tE4MN4/res_t1_input.html) | [N4](N4/results/20261218_104154_8k5B7c/plots_WFgmEQ/res_t1_input.html) |
| T1 进位 | [N0](N0/results/20261218_103219_W9t77k/plots_AIZB1H/res_t1_carry.html) | [N1](N1/results/20261218_103338_mpXGgD/plots_zZUL4M/res_t1_carry.html) | [N2](N2/results/20261218_103503_t1xVof/plots_BRcjZi/res_t1_carry.html) | [N3](N3/results/20261218_103836_nn8nuh/plots_tE4MN4/res_t1_carry.html) | [N4](N4/results/20261218_104154_8k5B7c/plots_WFgmEQ/res_t1_carry.html) |
| DFF 数据输入 | [N0](N0/results/20261218_103219_W9t77k/plots_AIZB1H/res_dff_input.html) | [N1](N1/results/20261218_103338_mpXGgD/plots_zZUL4M/res_dff_input.html) | [N2](N2/results/20261218_103503_t1xVof/plots_BRcjZi/res_dff_input.html) | [N3](N3/results/20261218_103836_nn8nuh/plots_tE4MN4/res_dff_input.html) | [N4](N4/results/20261218_104154_8k5B7c/plots_WFgmEQ/res_dff_input.html) |
| DFF 数据输出 | [N0](N0/results/20261218_103219_W9t77k/plots_AIZB1H/res_dff_output.html) | [N1](N1/results/20261218_103338_mpXGgD/plots_zZUL4M/res_dff_output.html) | [N2](N2/results/20261218_103503_t1xVof/plots_BRcjZi/res_dff_output.html) | [N3](N3/results/20261218_103836_nn8nuh/plots_tE4MN4/res_dff_output.html) | [N4](N4/results/20261218_104154_8k5B7c/plots_WFgmEQ/res_dff_output.html) |
| READ 控制 | [N0](N0/results/20261218_103219_W9t77k/plots_AIZB1H/res_read_control.html) | [N1](N1/results/20261218_103338_mpXGgD/plots_zZUL4M/res_read_control.html) | [N2](N2/results/20261218_103503_t1xVof/plots_BRcjZi/res_read_control.html) | [N3](N3/results/20261218_103836_nn8nuh/plots_tE4MN4/res_read_control.html) | [N4](N4/results/20261218_104154_8k5B7c/plots_WFgmEQ/res_read_control.html) |
| SHIFT 控制 | [N0](N0/results/20261218_103219_W9t77k/plots_AIZB1H/res_shift_control.html) | [N1](N1/results/20261218_103338_mpXGgD/plots_zZUL4M/res_shift_control.html) | [N2](N2/results/20261218_103503_t1xVof/plots_BRcjZi/res_shift_control.html) | [N3](N3/results/20261218_103836_nn8nuh/plots_tE4MN4/res_shift_control.html) | [N4](N4/results/20261218_104154_8k5B7c/plots_WFgmEQ/res_shift_control.html) |

- 总览只显示 RAW_COUNT、代表控制 READ_B0 和 SHIFT_D0、串行与算术溢出的原端和负载端。存储状态页展示实际支路电流。
- T1 的实际 I 端可接收外部 COUNT、低位进位或 SHIFT 回填。B9 进位为 ARITH_OVF。DFF 输入对应 READ 转存，输出对应 SHIFT 送出，D9 输出为 SERIAL_OUT。
- 八个详细页覆盖 80 个不同信号，含总览共 83 个。RAW_READ_B0、RAW_SHIFT_D0 仅在 CSV 中。每页保留完整采样，源触发标记取自原运行的事件表。

### 历史运行与原始数据

输入提交 `3057750a1b6edadee1588c8eaa2ec461a0bed3d2`。Drive 目录为 `BVM_Backages/BVM_SFQ_CIM/E5_Accumulation/T1_DFF_Shift_Counter_10b_v1`。每份 ZIP 仅含 raw.csv。下表保留原低五位和高五位分组的本地链接。原运行目录顶层的同名 HTML 仍是首版 WebGL 图，原始运行哈希与 QA 记录对应首版。

经典图每行一个信号，标签和图例在右侧。可框选时间范围，所有轨道联动，双击还原。单击图例可隐藏或恢复对应曲线。

| 用例 | 机械记录 | 原始数据 | 总览 | 控制 | 存储 | 输入和进位 | 暂存与移位 |
|---|---|---|---|---|---|---|---|
| N0 | [20261218_103219_W9t77k](N0/evidence/20261218_103219_W9t77k/run_qa.json) | [CSV](N0/results/20261218_103219_W9t77k/raw.csv) | [总览](N0/results/20261218_103219_W9t77k/plots_ETyJsx/res.html) | [低](N0/results/20261218_103219_W9t77k/plots_ETyJsx/res_control_low.html) · [高](N0/results/20261218_103219_W9t77k/plots_ETyJsx/res_control_high.html) | [低](N0/results/20261218_103219_W9t77k/plots_ETyJsx/res_state_low.html) · [高](N0/results/20261218_103219_W9t77k/plots_ETyJsx/res_state_high.html) | [低](N0/results/20261218_103219_W9t77k/plots_ETyJsx/res_count_low.html) · [高](N0/results/20261218_103219_W9t77k/plots_ETyJsx/res_count_high.html) | [低](N0/results/20261218_103219_W9t77k/plots_ETyJsx/res_shift_low.html) · [高](N0/results/20261218_103219_W9t77k/plots_ETyJsx/res_shift_high.html) |
| N1 | [20261218_103338_mpXGgD](N1/evidence/20261218_103338_mpXGgD/run_qa.json) | [CSV](N1/results/20261218_103338_mpXGgD/raw.csv) | [总览](N1/results/20261218_103338_mpXGgD/plots_UGJ1mB/res.html) | [低](N1/results/20261218_103338_mpXGgD/plots_UGJ1mB/res_control_low.html) · [高](N1/results/20261218_103338_mpXGgD/plots_UGJ1mB/res_control_high.html) | [低](N1/results/20261218_103338_mpXGgD/plots_UGJ1mB/res_state_low.html) · [高](N1/results/20261218_103338_mpXGgD/plots_UGJ1mB/res_state_high.html) | [低](N1/results/20261218_103338_mpXGgD/plots_UGJ1mB/res_count_low.html) · [高](N1/results/20261218_103338_mpXGgD/plots_UGJ1mB/res_count_high.html) | [低](N1/results/20261218_103338_mpXGgD/plots_UGJ1mB/res_shift_low.html) · [高](N1/results/20261218_103338_mpXGgD/plots_UGJ1mB/res_shift_high.html) |
| N2 | [20261218_103503_t1xVof](N2/evidence/20261218_103503_t1xVof/run_qa.json) | [CSV](N2/results/20261218_103503_t1xVof/raw.csv) | [总览](N2/results/20261218_103503_t1xVof/plots_rzYIHZ/res.html) | [低](N2/results/20261218_103503_t1xVof/plots_rzYIHZ/res_control_low.html) · [高](N2/results/20261218_103503_t1xVof/plots_rzYIHZ/res_control_high.html) | [低](N2/results/20261218_103503_t1xVof/plots_rzYIHZ/res_state_low.html) · [高](N2/results/20261218_103503_t1xVof/plots_rzYIHZ/res_state_high.html) | [低](N2/results/20261218_103503_t1xVof/plots_rzYIHZ/res_count_low.html) · [高](N2/results/20261218_103503_t1xVof/plots_rzYIHZ/res_count_high.html) | [低](N2/results/20261218_103503_t1xVof/plots_rzYIHZ/res_shift_low.html) · [高](N2/results/20261218_103503_t1xVof/plots_rzYIHZ/res_shift_high.html) |
| N3 | [20261218_103836_nn8nuh](N3/evidence/20261218_103836_nn8nuh/run_qa.json) | [CSV](N3/results/20261218_103836_nn8nuh/raw.csv) | [总览](N3/results/20261218_103836_nn8nuh/plots_n5ksh8/res.html) | [低](N3/results/20261218_103836_nn8nuh/plots_n5ksh8/res_control_low.html) · [高](N3/results/20261218_103836_nn8nuh/plots_n5ksh8/res_control_high.html) | [低](N3/results/20261218_103836_nn8nuh/plots_n5ksh8/res_state_low.html) · [高](N3/results/20261218_103836_nn8nuh/plots_n5ksh8/res_state_high.html) | [低](N3/results/20261218_103836_nn8nuh/plots_n5ksh8/res_count_low.html) · [高](N3/results/20261218_103836_nn8nuh/plots_n5ksh8/res_count_high.html) | [低](N3/results/20261218_103836_nn8nuh/plots_n5ksh8/res_shift_low.html) · [高](N3/results/20261218_103836_nn8nuh/plots_n5ksh8/res_shift_high.html) |
| N4 | [20261218_104154_8k5B7c](N4/evidence/20261218_104154_8k5B7c/run_qa.json) | [CSV](N4/results/20261218_104154_8k5B7c/raw.csv) | [总览](N4/results/20261218_104154_8k5B7c/plots_QG3bNT/res.html) | [低](N4/results/20261218_104154_8k5B7c/plots_QG3bNT/res_control_low.html) · [高](N4/results/20261218_104154_8k5B7c/plots_QG3bNT/res_control_high.html) | [低](N4/results/20261218_104154_8k5B7c/plots_QG3bNT/res_state_low.html) · [高](N4/results/20261218_104154_8k5B7c/plots_QG3bNT/res_state_high.html) | [低](N4/results/20261218_104154_8k5B7c/plots_QG3bNT/res_count_low.html) · [高](N4/results/20261218_104154_8k5B7c/plots_QG3bNT/res_count_high.html) | [低](N4/results/20261218_104154_8k5B7c/plots_QG3bNT/res_shift_low.html) · [高](N4/results/20261218_104154_8k5B7c/plots_QG3bNT/res_shift_high.html) |

五次求解和绘图退出码均为 0。表头、时间轴、数值有限性、输入快照、源事件和绘图数据已核对。CSV 在 0.17 到 0.19 ps 之间有一次 0.02 ps 间隔，保留原始时间戳。未抽点或插值。网页较大，建议按需逐页打开，大文件加载和缩放可能需要几秒。physical_review = PENDING。
