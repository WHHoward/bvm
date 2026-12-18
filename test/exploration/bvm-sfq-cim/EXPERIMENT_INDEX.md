# CIM 实验索引

[325 JJ F2 计算单元阶段基准](baselines/CIM_325JJ_F2_V1/README.md) · [冻结网表](baselines/CIM_325JJ_F2_V1/deck.cir) · [11 组归档索引](baselines/CIM_325JJ_F2_V1/RUN_INDEX.csv)

[BVM 阶段基准与冻结读取协议](BVM_STAGE_BASELINE.yaml) · [读取阶段总结](BVM_READING_CLOSEOUT.md) · [逐批资产与归档状态](ASSET_INDEX.md) · [逐运行定位表](BVM_READ_RUN_INDEX.csv)

| 阶段 | 实验定义与记录 | Google Drive |
| --- | --- | --- |
| E1 权重驻留 | [E1 索引](experiments/E1_weight_resident/README.md) | [E1/E2 共用 ZIP](https://drive.google.com/file/d/1I5ShHaPiDj22w-LjfSIh5jc7NOk6sTmS/view) |
| E2 初始单列 | [01_Initial](experiments/E2_column_chain/01_Initial/README.md) | [01_Initial](https://drive.google.com/drive/folders/1dHZWPtwb5GOs3b3GmcNPns7s09pjTczq) |
| E2 sJTL 对照 | [02_sJTL_Contrast](experiments/E2_column_chain/02_sJTL_Contrast/README.md) | [02_sJTL_Contrast](https://drive.google.com/drive/folders/1YnRxt2E3Rdb7QTdzWi24dcuUYqR-AalA) |
| E2 功能验证 | [03_Functional](experiments/E2_column_chain/03_Functional/README.md) | [03_Functional](https://drive.google.com/drive/folders/1-VX6xN2K3dcX3IJpRRQjGjYKDgkY7iCW) |
| E2 连续读取 | [04_Continuous_Read](experiments/E2_column_chain/04_Continuous_Read/README.md) | [04_Continuous_Read](https://drive.google.com/drive/folders/1_p8j51uOVbTl68zGDP8kwAjz5Dek0RAv) |
| E3.1 4×4 独立驱动 | [01_Independent_Drive](experiments/E3_local_array/01_Independent_Drive/README.md) | [01_Independent_Drive](https://drive.google.com/drive/folders/1YVxZSnVZAfNNV-FRkhw3987ebW2cWg4k) |
| E3.2a 共享行 SE | [02_Shared_SE](experiments/E3_local_array/02_Shared_SE/README.md) | [02_Shared_SE](https://drive.google.com/drive/folders/1iveZnj_4fM3rscTV9tH8S5P_RN1pTuTs) |
| E4 归约 | [E4 目录](experiments/E4_reduction/README.md) | [E4_Reduction](https://drive.google.com/drive/folders/1JYT8jzIasiv4NCi2SbGEXEPzEgylw3Iv) |
| E5 累加 | [E5 目录](experiments/E5_accumulation/README.md) | [E5_Accumulation](https://drive.google.com/drive/folders/1a8oCkX3mNDvBnKAwcdUhRsJzdhXxRXKZ) |

E1 与 E2 初始共用同一文件 ID。旧回执保存在原目录，现行路径、原路径、文件 ID、大小和 SHA-256 见 [Drive 路径迁移记录](DRIVE_MIGRATION.json)。

100 ps DEBUG 批次含 4 例。 [Drive ZIP](https://drive.google.com/file/d/10Ssx3iM370b_5tBVQFNBwdWJ9lmvncra/view?usp=drivesdk) · [归档回执](experiments/E2_column_chain/03_Functional/timing_100ps/handoff/archive_receipt.json)

E2 单列功能矩阵已覆盖全部 32 个组合。 [逐工况证据索引](experiments/E2_column_chain/03_Functional/FUNCTIONAL_EVIDENCE.md) · [28 例 STANDARD 归档回执](experiments/E2_column_chain/03_Functional/functional_standard/handoff/archive_receipt.json)

E2 混合权重 16 例已交付。 [混合权重索引](experiments/E2_column_chain/03_Functional/mixed_weight/README.md) · [RAW_ANALYSIS_ONLY Drive ZIP](https://drive.google.com/file/d/11bCQQtYEvIiF5K17nRRVDvjFZuIZtKoN/view?usp=drivesdk)

E3.04.03 含 C1、C2、C3 共 12 个固定 P2 工况。 [联合参数实验索引](experiments/E3_local_array/04_SE_Only_Shared_Row/03_Combined_Optimization/README.md)

E3.04.04 含 54 组固定电流裕量工况。 [电流裕量实验索引](experiments/E3_local_array/04_SE_Only_Shared_Row/04_Current_Margin/README.md) · [Drive 阶段目录](https://drive.google.com/drive/folders/1Hp_QD1JJ6PH3hOktOL2mRAY_Q9ifr-DX)

E1.05.02 包含 16 组 C1/C2 单元 SE-only 对照。 [实验索引](experiments/E1_weight_resident/05_5JJ_SE_Only_Margin/02_Optimized_Comparison/README.md)

[E3.04.07 最终筛选实验](experiments/E3_local_array/04_SE_Only_Shared_Row/07_Final_Selection/README.md) · [90 组证据索引](experiments/E3_local_array/04_SE_Only_Shared_Row/07_Final_Selection/RESULT_BRIEF.md)

[E3 C2 2×4 共享 WL／BL 选择写入与半选保持](experiments/E3_local_array/05_Shared_WL_BL_Write_2x4/README.md)

[C2 4×4 共享写线与按行读取](experiments/E3_local_array/06_Shared_WL_BL_Write_4x4/README.md) · [逐事件与半选分类](experiments/E3_local_array/06_Shared_WL_BL_Write_4x4/EVENT_INDEX.csv)

[C2 Local 共享写线、并行行读及四条列链](experiments/E3_local_array/07_C2_Local_Integration/README.md)

[C2 Local 手动网表与经典绘图（DIAG、U1）](manual/local_c2/README.md)

[DIAG_R0_T50：50 ps 间隔的共享写线及首次 R0 读取](manual/local_c2/DIAG_R0_T50/RESULT.md)

[350 ps 同行 SE 分流及独立 QB 终端对照（三组）](manual/local_c2/README.md)

[480 µA Local 小批次：三个对角行单选和全零权重四行同读](manual/local_c2/delivery/T50_SE480_FUNCTIONAL.md)

[C0 同列双项归并，J1211 和 J1221 各三组](manual/local_c2/delivery/COL0_ALL1.md)

[多列并行与混合权重固定测试：八组网表、运行和原始 CSV](manual/local_c2/delivery/MC_BATCH.md)

[全局清零后的逐行选择性写 1：四组 J1221 运行](manual/local_c2/delivery/RW_BATCH.md)

[权重一次装载、五轮连续读取：两组 J1221](manual/local_c2/delivery/RW_SEQ5.md)

[完整 C2 Local → C1 T1，首批七组单次读取](manual/local_c2_t1_c1/README.md)

[C1 T1 连续读出／复位验证，单次连续瞬态](manual/local_c2_t1_c1/T1_C1_READ_RESET_REPEAT/README.md)

[完整 C2 Local → 六位 T1 进位归并，五组单读](manual/local_c2_t1_6bit/README.md)

[六位 T1 的 V9 式 CB 公共节点对照，五组单读](manual/local_c2_t1_6bit_cbjoin/README.md)

[Y60 满载 B1 Carry 支路 3/5 级 sJTL：两组固定对照](manual/local_c2_t1_6bit_cbjoin/README.md#y60-满载-b1-carry-支路-sjtl-总数对照)

[Y60 满载 55511：B2、B3 各五级 Carry 支路](manual/local_c2_t1_6bit_cbjoin/ACC6_Y60_CBJOIN_CARRY55511/README.md)

[55511 进位网络的 Y00、Y15、Y30、Y49 固定补测](manual/local_c2_t1_6bit_cbjoin/README.md#55511-进位网络的四组权重输入补测)

55511 固定网络的[Part A 功能覆盖（19 组）](manual/local_c2_t1_6bit_cbjoin/CARRY55511_PartA/README.md)和[Part B CLK 时序（6 组）](manual/local_c2_t1_6bit_cbjoin/CARRY55511_PartB/README.md)。

[A2_W05_Y49 的 B2→B3 进位对照：55611、55711、55811](manual/local_c2_t1_6bit_cbjoin/README.md#a2_w05_y49--b2b3-进位延迟对照)

[55711 功能回归：24 组新增及 W05 历史引用](manual/local_c2_t1_6bit_cbjoin/CARRY55711_Regression/README.md)

[55711 一次装载、五轮连续计算 R1–R4](manual/local_c2_t1_6bit_cbjoin/CARRY55711_Continuous/README.md)

[55711 连续计算 R1/R4：D100、D090、D080 六组时序对照](manual/local_c2_t1_6bit_cbjoin/CARRY55711_Continuous_D/README.md)

[55711 连续计算 R1/R4 D090 下 T150、T140、T130 六组时序对照](manual/local_c2_t1_6bit_cbjoin/CARRY55711_Continuous_T/README.md)

[55711 D090/T140 连续回归和 INT4 输入位平面](manual/local_c2_t1_6bit_cbjoin/CARRY55711_D090_T140_INT4/README.md)

[55711 连续计算 R1/R4 D090 下 T120、T110、T100 六组重叠计算](manual/local_c2_t1_6bit_cbjoin/CARRY55711_D090_Overlap_A/README.md)

[55711 连续计算 R1/R4 T100 下 D085、D080 四组重叠计算](manual/local_c2_t1_6bit_cbjoin/CARRY55711_T100_Overlap_A/README.md)

[55711 方案 B 分级时钟 R1、R4、M3 各两组](manual/local_c2_t1_6bit_cbjoin/CARRY55711_Split_CLK_B/README.md)

[T100 分级时钟 Carry 对照 55711、55611、54711](manual/local_c2_t1_6bit_cbjoin/Carry_T100_Split_Comparison/README.md)

[55711 分级时钟 T100 每位 SUM 单只 jtl2 对照](manual/local_c2_t1_6bit_cbjoin/CARRY55711_SUM_1JTL2/README.md)

[325 JJ T100 回归与混合权重验证](manual/local_c2_t1_6bit_cbjoin/CARRY55711_325JJ_T100_Functional/README.md)

[325 JJ R7 时序对照 F1 和 F2](manual/local_c2_t1_6bit_cbjoin/CARRY55711_325JJ_R7_Timing/README.md)

[325 JJ F2 回归与 R7 长进位链](manual/local_c2_t1_6bit_cbjoin/CARRY55711_325JJ_F2_Regression/README.md)

[325 JJ F2 历史回归 R2、M2、R5、R6](manual/local_c2_t1_6bit_cbjoin/CARRY55711_325JJ_F2_Final_Regression/README.md)

[E5 标准 DFF 与三位 T1 移位计数器 V1 · D0、S0～S4](manual/t1_dff_shift_counter_v1/README.md)

[E5 十位 T1 + 普通 DFF 移位计数器 · N0～N4](manual/t1_dff_shift_counter_10b_v1/README.md)

[E5 十位 T1 四路固定输入、竞争校准和连续位平面](manual/t1_dff_fixed4_input_v1/README.md)

[R3 真实 4×4 阵列与十位 T1 / D²FF 首例 P32](manual/bvm4x4_t1_d2ff_v1/P32/README.md)

[R3 全一权重 D60 与 H540 · 全程状态图](manual/bvm4x4_t1_d2ff_v1/README.md)

[R3 混合输入 M207 与 H540 短时序对照](manual/bvm4x4_t1_d2ff_v1/README.md)

[R3 M900_T200 · 全一权重和四个全选位平面](manual/bvm4x4_t1_d2ff_v1/M900_T200/README.md)

[R3 连续两笔 · SEQ900_540_T200](manual/bvm4x4_t1_d2ff_v1/SEQ900_540_T200/README.md)

[R3 连续两笔 · SEQ900_0_T200](manual/bvm4x4_t1_d2ff_v1/SEQ900_0_T200/README.md)

[R3 M900_T180 · COUNT 到 READ 为 180 ps](manual/bvm4x4_t1_d2ff_v1/M900_T180/README.md)
