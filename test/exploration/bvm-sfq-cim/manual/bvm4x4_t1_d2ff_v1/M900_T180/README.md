# M900_T180 · 四个全选位平面

继承 [M900_T200](../M900_T200/README.md) 运行 20261218_171212_OPHSmU，基底 `5d6490159de7b0d0304c51fbce71976fb2009741`。本次实际输入提交 `4293a99ca9f544d972e294e0444887ee7b054c14`，运行 `20261218_191858_njaSMY`。

[网表](deck.cir) · [刺激](stimulus.inc) · [写入](WRITE_INDEX.csv) · [13 个理论状态及逻辑观察窗](EVENT_INDEX.csv) · [输入清单](CASE_MANIFEST.json) · [来源](SOURCE_MANIFEST.json) · [探针](PROBE_MAP.csv) · [绘图配置](PLOT_GROUPS.json)

四行 W 与 X 均为 15。权重只在开头装载一次，P3 至 P0 均选中四行，每条 SE 总源 480 µA，1/5/1 ps。阵列接线、器件、偏置和读写脉冲形状沿用父运行。仅将每轮 COUNT 到 READ 由 200 ps 缩至 180 ps，相邻 COUNT 间隔为 380 ps。其余相邻时间间隔保持 100 ps，偏置 10 ps 建立后保持至 2020 ps。源时刻与接收引脚到达时间分开。

| 位平面 | COUNT 源 ps | 逻辑检查窗 ps | READ 前末 20 ps | READ 源 ps | 下一操作 ps | 理论 COUNT 后 T1 |
|---|---:|---|---|---:|---|---:|
| P3 |400|[540,570)|[560,580)|580|SHIFT 680|60|
| P2 |780|[920,950)|[940,960)|960|SHIFT 1060|180|
| P1 |1160|[1300,1330)|[1320,1340)|1340|SHIFT 1440|420|
| P0 |1540|[1680,1710)|[1700,1720)|1720|DONE 1820，SAMPLE 1920|900|

初态窗 [350,390) ps，末次检查窗 [1980,2010) ps。逻辑检查按下一事件或终点前 40～10 ps 登记。原有模拟恢复误差带、电压安静带和至少 20 ps 保持判据不变，未自动判位或复算恢复。四个 READ 前窗口均保留全部原始数据。

每平面 C0→C3 理论贡献均为 4，每列总计 16。三次 SHIFT 后理论值 120、360、840。最终预期 B9→B0 为 1110000100，B2、B7、B8、B9 各输出一次，SHIFT_SPILL 和 OVF_OUT 无有效溢出。控制接收理论次数为 READ 40、SHIFT 30、DONE 10、SAMPLE 10。以上只作数学参考，physical_review=PENDING。

[本地 CSV](results/20261218_191858_njaSMY/raw.csv) · [离线 HTML 包](handoff/M900_T180_20261218_191858_njaSMY_html.zip) · [日志](evidence/20261218_191858_njaSMY/josim.log) · [运行状态](evidence/20261218_191858_njaSMY/run.txt) · [机械 QA](evidence/20261218_191858_njaSMY/run_qa.json) · [逐页校验与精确量程](evidence/20261218_191858_njaSMY/HTML_INDEX.csv)

原始数据 201999 行、181 列，0 至 2019.99 ps。相邻间隔按实存时间统计为 0.01 ps × 201997，0.02 ps × 1。时间严格递增，数值有限，未补点。三个状态页仅合并完全恒定平台内部样点，已逐位还原核对。各页纵轴独立按本窗口所有轨道极值上下各加 5% 跨度。解压时请保留同目录 plotly.min.js。

| 页面 | 时间窗 ps | 原窗行数 | 绘图行数 | 轨数 | 标线 | 纵轴范围（约） | 字节 |
|---|---|---:|---:|---:|---:|---|---:|
| [res_t1_state.html](results/20261218_191858_njaSMY/plots__vlitfdv/res_t1_state.html) | [0,2020) | 201999 | 108743 | 10 | 13 | -40.6839 至 218.409 µA | 24321925 |
| [res_d2ff_state.html](results/20261218_191858_njaSMY/plots__vlitfdv/res_d2ff_state.html) | [0,2020) | 201999 | 82743 | 10 | 13 | -22.2118 至 466.448 µA | 18660070 |
| [res_result_state.html](results/20261218_191858_njaSMY/plots__vlitfdv/res_result_state.html) | [0,2020) | 201999 | 87030 | 10 | 13 | -22.4379 至 224.248 µA | 19359062 |
| [res.html](results/20261218_191858_njaSMY/plots__vlitfdv/res.html) | [1860,1980) | 12000 | 12000 | 11 | 1 | -0.269804 至 1.36341 mV | 3085692 |

本次在用例目录执行 `bash run.sh --html`。只重画第四次 READ 前窗口可执行

```bash
bash run.sh --html-only results/20261218_191858_njaSMY --page res_t1_state.html --page res_t1_input.html --time-start-ps 1700 --time-end-ps 1720
```
