# E5 · 标准 DFF 与三位 T1 移位计数器 V1

在本目录运行以下命令。每次新求解写入独立目录。已有结果只需重画时用第三条。

```bash
(cd S3 && bash run.sh --html)
bash run.sh --all
(cd S3 && bash run.sh --html-only results/20261217_192901_335TnO)
```

第二条依次执行 D0、S0、S1、S2、S3、S4，出错停止。单例去掉 `--html` 只求解。第三条使用本批 S3 的实际目录。每个用例可直接编辑 deck.cir、stimulus.inc、sources_work。更改事件或探针时同步修改 EVENT_INDEX.csv、PROBE_MAP.csv 及公共 run.sh 的绘图清单。登记和事件表均为手写输入说明，脚本不按登记重建网表。实际输入以 results/<RUN_ID> 快照为准。原登记哈希只覆盖首批。

## 电气接口

来源提交为 `4c42bd315ed2bace9118adb40ab3d7998192e86d`。[F2 冻结源](../../baselines/CIM_325JJ_F2_V1/sources_work/) 提供 JJ 模型、T1、sJTL、CB、jtl2 和 dcsfq2。标准 [THmitll_DFF](../../../../../circuits/standard/DFF.cir) 端口依次为 a、clk、q。逐文件哈希见 [CASE_MANIFEST.json](CASE_MANIFEST.json)。

- 所有驱动源正向 1.2 mV，1/2/1 ps，经串联 2 Ω、dcsfq2、jtl2。D0 的 DATA 和 CLK 独立。三位链只向 B0 送 COUNT。READ 和 SHIFT 各用三套同拍独立源，分别只到 T1 和 DFF。没有分配树或 BVM。
- 每个 T1 的三路偏置各自从 0 到 10 ps 线性升至 1.8 mV。DFF 沿用源文件内四路电流偏置，0 到 5 ps 升至 175、222、175、175 μA。其他子电路偏置保持原样。
- T1.S → 一只 jtl2 → DFF.a。这里没有并联 12 Ω。B0.C、B1.C 各经五只 sJTL 和一只 CB，D0.q、D1.q 各经一只 jtl2 和另一只 CB，两只 CB 输出在高一位 T1.I 汇合。B0 无移位反馈。连接和间隔均为初始试验条件。
- 单颗 DFF 的 Q、三位链的 SERIAL_OUT 分别直接观察对应 q，后接一只 jtl2 和 12 Ω，另存 Q_LOAD 或 SERIAL_LOAD。SERIAL_OUT 为 D2.q，无回绕。ARITH_OVF 为 B2.C，单独经两只 jtl2 到 OVF_OUT 和 12 Ω。L9、L3 分别记录 T1、DFF 内部支路，具体端点和正方向见各例 PROBE_MAP.csv。

## 观察约定

步长 0.01 ps。首个触发前 200 ps 观察启动。事件表起点是源触发，不代表引脚到达。窗口左闭右开至下一事件，最后延续到终点。末事件留 210 ps。D0 在 400～800 ps 留出保持观察段。S0～S4 槽间隔为 200 ps，未据此判定裕度或频率。

EVENT_INDEX.csv 中所有 expected 字段都是理论预期。状态串按 B2→B0 或 D2→D0，进位列依次为 B0、B1、B2。COUNT 分段编号。intermediate 是中间左移，result 标记最终读出帧，只有 result 的 SHIFT 对应串行结果时隙，位序为 2、1、0。READ 预期将状态转入 DFF，SHIFT 预期左移写回并清空 DFF。两阶段均预期无算术进位。三次读移结束后预期全零。S4 两帧之间没有额外操作。全程原始波形待人工判断。

| 用例 | 理论结果 | 各 COUNT 段理论进位 (B0,B1,B2) |
|---|---|---|
| D0 | 五次 CLK 的 Q 为 0、1、0、1、0 | 无 |
| S0 | 000 | 空链 (0,0,0) |
| S1 | 010 | (0,0,0) |
| S2 | 110 | (1,0,0) |
| S3 | 100 | (0,0,0)，(1,1,0)。第二段状态 010 → 011 → 100 |
| S4 | 101 / 010 | (2,1,0)，(1,0,0) |

## 本批运行

实际输入提交 `41b841d1d8216a3d00cf3aadd4b51b3f78659f20`。[运行、文件大小及 SHA-256](RUN_INDEX.csv)。Drive 目录为 BVM_Backages/BVM_SFQ_CIM/E5_Accumulation/T1_DFF_Shift_Counter_v1，每个 ZIP 仅含 raw.csv。图和原始数据链接指向本地。

| 用例 | 事件与预期 | 运行记录 | 原始数据 | 经典图 |
|---|---|---|---|---|
| [D0](D0/deck.cir) | [事件表](D0/EVENT_INDEX.csv) | [20261217_192827_CvXG0p](D0/evidence/20261217_192827_CvXG0p/run_qa.json) | [CSV](D0/results/20261217_192827_CvXG0p/raw.csv) | [res.html](D0/results/20261217_192827_CvXG0p/res.html) |
| [S0](S0/deck.cir) | [事件表](S0/EVENT_INDEX.csv) | [20261217_192833_k8sD4q](S0/evidence/20261217_192833_k8sD4q/run_qa.json) | [CSV](S0/results/20261217_192833_k8sD4q/raw.csv) | [res.html](S0/results/20261217_192833_k8sD4q/res.html) |
| [S1](S1/deck.cir) | [事件表](S1/EVENT_INDEX.csv) | [20261217_192839_pBF8Ai](S1/evidence/20261217_192839_pBF8Ai/run_qa.json) | [CSV](S1/results/20261217_192839_pBF8Ai/raw.csv) | [res.html](S1/results/20261217_192839_pBF8Ai/res.html) |
| [S2](S2/deck.cir) | [事件表](S2/EVENT_INDEX.csv) | [20261217_192851_b2LRaH](S2/evidence/20261217_192851_b2LRaH/run_qa.json) | [CSV](S2/results/20261217_192851_b2LRaH/raw.csv) | [res.html](S2/results/20261217_192851_b2LRaH/res.html) |
| [S3](S3/deck.cir) | [事件表](S3/EVENT_INDEX.csv) | [20261217_192901_335TnO](S3/evidence/20261217_192901_335TnO/run_qa.json) | [CSV](S3/results/20261217_192901_335TnO/raw.csv) | [res.html](S3/results/20261217_192901_335TnO/res.html) |
| [S4](S4/deck.cir) | [事件表](S4/EVENT_INDEX.csv) | [20261217_192912_Ywj7GO](S4/evidence/20261217_192912_Ywj7GO/run_qa.json) | [CSV](S4/results/20261217_192912_Ywj7GO/raw.csv) | [res.html](S4/results/20261217_192912_Ywj7GO/res.html) |

六次求解和绘图退出码均为 0。已核对输入快照、源电压与事件表、表头、有限值、时间递增、HTML 轨道及完整采样数据。各 CSV 在 0.17～0.19 ps 间有一次 0.02 ps 间隔，保留原时间戳。机械检查未判定数据功能。
