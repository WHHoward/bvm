# 325 JJ F2 计算单元阶段基准 V1

2026-12-17，用户选定 `CIM_325JJ_F2_V1` 作为 4×4 C2 Local 与六位 T1 计算单元的阶段设计基准。登记所依据的仓库版本为 `35c71a0f25e5c6cb7ad2a017e70e7d64bd1cf9be`。本次只冻结设计和既有证据的引用，保留各运行原有的证据等级。本次没有求解、波形判读或后端设计。

**适用范围限于名义参数、六路独立时钟激励和 12 Ω 测试负载。** 真实后端接收、物理时钟分配和工艺裕度均待验证。9.09 GHz 是由 110 ps 周期换算的标称计算频率，未确定最高频率。

[机器可读基准](BASELINE.yaml) · [参考网表](deck.cir) · [冻结源](sources_work/) · [参考激励](stimulus.inc) · [逐位时窗](read_schedule.csv) · [探针](PROBE_MAP.csv) · [11 组运行与归档](RUN_INDEX.csv) · [文件校验](SHA256SUMS)

## 电路与时序

- 16 个 [C2 5JJ BVM](sources_work/bvm_cell_0923_v9_bse_c2.cir)，沿用 [C2 源版本](../../BVM_STAGE_BASELINE.yaml)。WL、SE 按行共享，BL 按列共享。每格 SL 接独立 BQ。C0→C3 位权为 1、2、4、8，输入按 R0→R3 排列。
- 四列 Local 采用 J1221。各列 R0→R3 的 sJTL 数为 1、2、2、1。B1→B5 的 Carry 支路依次为 5、5、7、1、1 级 sJTL。B1～B3 的 Local 末级 CB 和进位 CB 在对应 T1 输入汇合。
- 每位 SUM 从 T1 经一只 jtl2 接原 SUM_OUT 和 12 Ω 负载。OVF 保留两只 jtl2。按实例展开，BVM、BQ、sJTL、CB、T1、dcsfq2、jtl2 分别贡献 80、48、43、42、66、18、28 个 JJ，共 325 个。
- 15 ps 全局清零，65、115、165、215 ps 逐行选择性写 1，WL/BL 总源为 ±400 μA，1/9/1 ps。权重只装载一次。选中行 SE 总源为 480 μA，1/5/1 ps。此处为阵列实际激励，保留原单元阶段基准的独立记录。
- 每位使用独立的 1.2 mV、1/2/1 ps 触发源，经 2 Ω、dcsfq2 和 jtl2 驱动 T1。D 从本轮 SE 槽起点算至该位 CLK_RAW 源触发起点。实际 CLK_B0～B5 另有探针。

| 位 | D（ps） | 五轮 CLK_RAW 起点（ps） |
|---|---:|---|
| B0、B1、B2 | 70 | 335、445、555、665、775 |
| B3 | 85 | 350、460、570、680、790 |
| B4 | 100 | 365、475、585、695、805 |
| B5 | 110 | 375、485、595、705、815 |

SE 槽始于 265、375、485、595、705 ps。X 全零时仍触发全部时钟。M2、M3 使用前四轮，终点 775 ps，其余九组终点 885 ps。步长 0.01 ps，Timing 共 92 列（含时间）。每位 SUM 观察窗从本位 CLK_RAW 至同位下一次触发，末轮至仿真终点，左闭右开。B5 触发可与下一 SE 槽同时发生，跨轮输入和进位保留完整波形。

## 源文件与复核

本目录按字节复制首个 [F2 R7](../../manual/local_c2_t1_6bit_cbjoin/CARRY55711_325JJ_R7_Timing/F2_R7_T110/README.md) 的实际输入。保留 `sources_work/` 名称以闭合原始 .include 路径。这里的八份源文件均为冻结副本。参考激励只代表 R7。四轮和五轮网表仅 .tran 终点不同，另见 [四轮网表](../../manual/local_c2_t1_6bit_cbjoin/CARRY55711_325JJ_F2_Final_Regression/M2_T110/deck.cir)。逐组使用索引中的输入提交、网表、激励和调度表，路径相对于仓库根目录。

从仓库根目录核验冻结文件，无需调用 JoSIM。

```bash
cd test/exploration/bvm-sfq-cim/baselines/CIM_325JJ_F2_V1
sha256sum -c SHA256SUMS
```

## 运行与原始数据

| 历史批次 | 计入工况 | 轮数 | 实际输入提交 | 登记提交 |
|---|---|---:|---|---|
| [R7 时序](../../manual/local_c2_t1_6bit_cbjoin/CARRY55711_325JJ_R7_Timing/README.md) | 仅 F2_R7，排除 F1 | 5 | `3a94fc23` | `8e1d9292` |
| [F2 回归](../../manual/local_c2_t1_6bit_cbjoin/CARRY55711_325JJ_F2_Regression/README.md) | R1、R3、R4、M3、R7-A、R7-B | 29 | `0dc3aa11` | `24157863` |
| [最后四组](../../manual/local_c2_t1_6bit_cbjoin/CARRY55711_325JJ_F2_Final_Regression/README.md) | R2、M2、R5、R6 | 19 | `e067e6a9` | `35c71a0f` |

Drive 路径为 `BVM_Backages/BVM_SFQ_CIM/E4_Reduction/02_C2_Local_Six_Bit_CB_Join/<batch>/`。每包唯一成员为 raw.csv。按 [索引](RUN_INDEX.csv) 的 run ID、原始文件名和 ZIP SHA-256 定位，解压后用 CSV SHA-256 核验。私有 ID、链接留在原批次回执。

**命名勘误**　R2、M2、R5、R6 的历史包均以 `CIM225_` 开头。四份网表与同轮数的 325 JJ F2 网表一致。已在索引中标注原名，未改名、覆盖或重新打包。上次交付文字中的最后一批输入短号误写为 `0dc3aa11`，本索引按实际输入提交 `e067e6a9` 记录。

机械复核覆盖 11 个唯一运行、53 轮。逐组核对本地 CSV 哈希、输入提交与快照、调度表、历史 QA 与归档回执。Drive 文件 ID、目录、文件名、字节数和 SHA-256 已通过云端元数据核对。ZIP 内容及解压哈希沿用原打包校验记录，本次未回下载。

## 已报告的波形判读

据用户于 2026-12-17 转述的 ChatGPT 独立原始波形分析，11 份 CSV 共 **53/53 轮计算正确**，BQ、Local、T1 输入、Carry 和 SUM 计数均符合理论。报告的最大已测数据到达时间为 **121.34 ps**，最大已测 SUM 峰值延迟为 **137.63 ps**。两项均限于上述样本。原分析的逐事件判据、计时起点和极值所在轮次未随本次登记提供，本次未独立复算，机械校验不作功能判据。

## 337 JJ 双级 SUM 对照

保留 [337 JJ 原始批次](../../manual/local_c2_t1_6bit_cbjoin/CARRY55711_Split_CLK_B/README.md) 和 [R1_T100 原网表](../../manual/local_c2_t1_6bit_cbjoin/CARRY55711_Split_CLK_B/R1_T100/deck.cir)。该网表每位 SUM 多一只双结 jtl2，共多 12 个 JJ。其原时序为 T100、D70/85，负载仍为 12 Ω。该版本只作后续真实负载验证的结构对照，未计入本次 F2 的 53 轮。
