# V9 实际基线核对

【已由网表证实】本报告基于 GitHub `WHHoward/bvm` 的 master `c9ad9c14adb46c8e57e6cd8136d1e0bc188a9506`，开始时远端 SHA 与本地一致。电气依据为 `../sfq_clock_two_read_v1/template/deck_v9_shared_row_se_bl.cir` 和同目录 `source_manifest.json` 的 11 文件闭包；不是旧 4×4 平台说明或模板注释。逐实例连接/原文件行号见 [instance_inventory.csv](instance_inventory.csv)，所有输入 SHA 和子电路端口见 [netlist_audit.json](netlist_audit.json)。

## 1. 单元、位权与真实连接

【已由网表证实】四条 WL 按行、四条 BL 按列、四条 SE 按行真实共节点。单元实例为 `XBVM_RrCc WL_Rr BL_Cc SE_Rr SL_RrCc BVM`，端口严格为 `BVM WL BL SE SL`。每个 SL 独立进入一只 `BQ IN OUT`，不是 shared-QB。BVM 内 `B_SE` 和 `R_BSE=15Ω` 都激活；存储侧 JM1/JM2 和读侧 JS1/JS2 另有真实独立器件。所有器件值以冻结文件为准，不能以历史 U039 参数直接替换。

【已由网表证实】激励生成函数 `scripts/bvm_stimulus.py::make_v9_stimulus` 将 A 的 bit(r−1) 送行 SE_Rr，将 B 的 bit(4−c) 送列 BL_Cc。单元的数学权重为 `D=(r−1)+(4−c)=r+3−c`。以下是连接与位权映射，不是实验成功判定：

| 行/列 | C1: B3 | C2: B2 | C3: B1 | C4: B0 |
|---|---|---|---|---|
| R1: A0 | D3 | D2 | D1 | D0 |
| R2: A1 | D4 | D3 | D2 | D1 |
| R3: A2 | D5 | D4 | D3 | D2 |
| R4: A3 | D6 | D5 | D4 | D3 |

【已由网表证实】七条斜对角线有 `[1,2,3,4,3,2,1]` 个单元。每个收集层使用 sJTL→单输入 CB；前级 CB 输出与下一单元 BQ 输出在 MERGE_Dk_Ln 共节点汇合。CB 的端口是 `.subckt CB IN OUT`，不能将其计为标准双输入全加器。

【已由网表证实】阵列输出到 T1_D0 前有一只 `D0_JTL`。D1–D6 每级的前级 T1 Carry 先经过 sJTL 链、再经 Carry CB，输出直接接本级 `T1_I_Dk`，与本位最后阵列 CB 输出合流。Carry sJTL 数为 `[1,1,5,2,1,1]`。D6 的 `XCB_D6_L1` 与 `XCB_CARRY_D6` 均激活并输出到 `T1_I_D6`；`XMERGE_D6` 被注释。中间 Carry 无额外 12Ω 终端。

【已由网表证实】每个 T1 为七端口 `I CLK S C N_BIAS1 N_BIAS2 N_BIAS3`，三路外部电压 bias 都以 PWL 在 10 ps 达到 1.8 mV。七路 Sum 各经过两只 `jtl2` 后接 12Ω；最后 T1_D6.C 进入 `THmitll_DFF a clk q` 的 `DFF_IN`，DFF_O 接 12Ω。这只 DFF 是末位数据路径器件，不是一个八位结果寄存器。

## 2. 单核实例数量（激活实例而非 include 文件数）

【已由网表证实】`netlist_audit.py` 跳过注释、解析子电路端口并递归展开 X 实例。此次闭包中活跃模块内部无嵌套 X，故 top-level 与 expanded module 数一致；MERGE 虽被 include，但活跃数为零。

| 模块 | 单核实例 | 每实例 JJ | 展开 JJ | 说明 |
|---|---:|---:|---:|---|
| BVM | 16 | 5 | 80 | 包括 B_SE |
| BQ（QB） | 16 | 3 | 48 | 实际有 BJ1/BJ2/BJ3；注释 BJ4 不计 |
| sJTL | 31 | 1 | 31 | 阵列20、Carry11 |
| CB | 22 | 2 | 44 | 阵列16、Carry6 |
| T1 | 7 | 11 | 77 | 冻结 tunable snapshot |
| THmitll_DFF | 1 | 7 | 7 | 最终 bit7 路径 |
| DCSFQ2 | 8 | 3 | 24 | 独立时钟整形支路 |
| jtl2 | 22 | 2 | 44 | 时钟8、Sum14 |
| D0_JTL | 1 | 1 | 1 | D0 数据入口 |
| THmitll_MERGE | 0 | 7（定义内） | 0 | 只有库定义 |
| 合计 | 124 个活跃 X 实例 | — | 356 | 不包括外加外围 |

【已由网表证实】阵列 sJTL 按 D0…D6 分布为 `[1,2,4,6,4,2,1]`，合计20；加 Carry11 得31。`jtl2` 与 `D0_JTL`、`sJTL` 是不同模块，不混为“JTL 一只”。计数不是版图面积、功耗或已验证逻辑门数。

## 3. 当前时钟、刺激与输出

【已由网表证实】当前 USER_CASE.env 是 A=15、B=15、ROUNDS=3，READ_INTERVAL/CLOCK_PERIOD=80 ps、SE_CLOCK_DELAY=68 ps、WRITE_START=50 ps、FIRST_READ=110 ps、DT=0.01 ps、STOP=400 ps。READ 起点110/190/270 ps，clock PWL 起点178/258/338 ps。历史90/78实验保存在独立 run；当前默认没有变为90/78。

【已由网表证实】仅一次全16单元 WRITE1，WL/BL 源400µA；读取 WL 静默、所选列 BL400µA 与所选行 SE375µA 同时驱动。375µA 是共享行源总值，不是每单元支路值。I/O 脉冲 rise/hold/fall=1/9/1 ps；clock=1.2mV、1/2/1 ps，8路 PWL 同排程、各有2Ω→DCSFQ2→jtl2。刺激共20个源：4WL+4BL+4SE+8CLK。

【已由网表证实】八路独立时钟源同步排程，不代表已有一个可驱动多核的物理时钟分配树。主平台当前只能让同一 A/B 重复 ROUNDS 次；V9 `make_v9_stimulus` 未接入逐轮不同操作数。文件其他位置的 legacy `ROUND_CASES` 不能据此视为 V9 复用控制已实现。

【已由网表证实】八个默认观测端口按低位到高位为 `V(S_D0_OUT)`…`V(S_D6_OUT)`、`V(DFF_O)`；第7位来自末端 Carry 的 DFF。模板仅默认打印这8个电压，没有当前时钟/内部 JJ 数据。模板头部仍写有“SE cell-local”、170/370 ps等历史注释；这些注释被实际连接和外部 stimulus.inc 覆盖，不作为拓扑或时间依据。

【待物理验证】源 PWL 起点不是内部 CLK 到达，也不是输出有效时刻；不能由80 ps配置推出已建立80 ps系统启动间隔。七路 Sum 和 DFF_O 的脉冲需在完整捕获窗内转为带 valid 的八位字；无脉冲的0位必须由每轮预清零与窗口结束协议定义，不能直接把“没看到脉冲”作为即时零值。

【待物理验证】T1 和当前 DFF 子电路端口均没有显式 reset。跨输入恢复、清空/残余态、BVM写入1后多次选择读的保持性，需要独立时序验证。模型中的 clear 只约束新捕获寄存器/累加器，不代表对实际 T1 发出了不存在的 reset 引脚。

## 4. 冻结来源

【已由网表证实】源目录是 `../sfq_clock_two_read_v1/template/sources_frozen/`。11个文件及 SHA 全部通过 `source_manifest.json` 检查；[netlist_audit.json](netlist_audit.json) 保存其完整路径/完整 SHA、模型声明的具体来源、各模块端口和 JJ 名称。关键身份如下：

| 来源 | SHA-256 | 标签 |
|---|---|---|
| 模板 deck_v9_shared_row_se_bl.cir | `2ea1cee249ad8939003b1108fda41a65dda81e12afd43d53fefaecb4c529392b` | 已由网表证实 |
| source_manifest.json | `3e1d6ba694aad927c4797e9282163c8a4d65e5f0527f3c01d99a77eb2b0346d4` | 已由网表证实 |
| 01_bvm_cell_0923.cir | `76b7b90b4e58cc45d55adc24d1bc6e626957461a2abe21ca4a33319d58ac6489` | 已由网表证实 |
| 注册 V9_analysis/deck.cir | `474a254f4511fb46bea6afd36500aa28111323f23f1be66b720170ee297ccb70` | 已由网表证实 |

【已由网表证实】已独立核对模板与注册 V9_analysis/deck.cir：忽略注释、`.print` 和 `.tran` 后主体相同。该 reference 的 origin_head 为 `8baf65df95186125a069a26522dfff92b0a8d1c1`。source_manifest 说明 V10 的 SE 端口/D4 Carry sJTL 不同，不能把 V10 模板当作等价电气主体。

【已由网表证实】现有 FULL256 索引256行和90ps对照索引8行，其 `SCIENTIFIC_STATUS` 全部仍为 `NOT_ANALYZED`。本研究只读取该元数据，不读取/积分其 raw，也不据机械 QA 认定核心为理想乘法器。
