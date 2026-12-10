# BVM 读取阶段收尾与 CIM 架构路线

2026-12-10 登记。用户选定 C2 优化 5JJ BVM 为后续 CIM Local 与 Core 的阶段性设计基准。正式基准网表位于 `circuits/bvm/`，由历史 C2 源逐字节复制。冻结清单登记了正式网表、历史来源、当前 QB 和 JJ 模型的路径与 SHA-256。原始 V9 5JJ 保留为历史性能对照，原始 4JJ 保留为未来降低器件数量的备选。其他版本保留为设计空间探索记录。 [正式 C2 网表](../../../circuits/bvm/bvm_cell_0923_v9_bse_c2.cir) · [阶段设计基准](BVM_STAGE_BASELINE.yaml)

## 冻结协议

| 项目 | 登记值 | 适用范围 |
| --- | --- | --- |
| C2 SE 输入网络 | B_SE area 1.0，R_BSE 5 Ω，R_SE 20 Ω，L_PSE 5 pH | 原 C2 源定义存储及读取核心 |
| 单 BVM 标称 SE 幅值 | 115 µA | 已登记的理想电流源单元设计入口 |
| 1×4 共享 SE 标称总幅值 | 460 µA | 共享 SE 行源，独立 WL／BL 写入 |
| 集成候选总幅值 | 480 µA | 后续阵列集成候选点 |
| SE 读脉冲 | 1／5／1 ps | 上升／保持／下降 |
| 独立 WL／BL 写入 | 写 0 为 −100 µA，写 1 为 +100 µA；1／9／1 ps | 已有逐格独立驱动 fixture，共享 WL／BL 协议待定 |

本记录冻结阶段性设计输入。全局计量、接收链路 Gate、真实驱动及论文级结论各自沿用其证据和授权流程。冻结依据是用户的架构取舍，以及用户与 ChatGPT 已报告的原始数据复核；本次工作核验源、归档和索引，未重新计算科研指标。 [逐批资产索引](ASSET_INDEX.md)

## E1、E2 与 E3 的已交付证据

[资产索引](ASSET_INDEX.md) 按批次列出研究目的、目录、矩阵、机械 QA、复现提交和 Drive 回执。[逐运行表](BVM_READ_RUN_INDEX.csv) 可按运行 ID 查实际配置、WSL 路径、源与 raw 哈希及所属 ZIP。下面的人工复核摘要保留会话归属；具体工况及边界仍以原始证据为准。

| 研究主题 | 阶段结论或待分析项 | 证据入口 |
| --- | --- | --- |
| WL／SE 读取门控与边界 | 已完成 4JJ／5JJ 门控、SE 幅值及边界对照。机械 QA 与门控功能判位分别记录；本次未收到可逐运行引用的人工门控判位表。 | [门控入口](experiments/E1_weight_resident/02_Read_Gating/README.md) |
| SE-only 读取及读取结探索 | 单元 SE-only、脉宽、4JJ 读取结与 B2 裕量均有独立运行。机制判断及未附人工判位的工况留待科研复核。 | [SE-only](experiments/E1_weight_resident/03_SE_Only_Read/README.md) · [读取结对照](experiments/E1_weight_resident/04_Read_Junction_Optimization/README.md) |
| 权重驻留与非破坏性读取 | 用户报告初始 E1 权重驻留结果正常。用户与 ChatGPT 在 75 个 1×4 电流裕量／历史对照工况未观察到 L_M2 极性翻转。适用范围为对应仿真、观测量与窗口。 | [初始 E1/E2](../bvm-sfq-cim-resident-phase1/RESULT_BRIEF.md) · [电流裕量](experiments/E3_local_array/04_SE_Only_Shared_Row/04_Current_Margin/RESULT_BRIEF.md) |
| E2 单列、混合权重与连续读取 | 用户与 ChatGPT 报告 1211、1121 在全一权重下各 16 种输入均通过，1211 的 16 个混合权重工况也通过。保留两配置时序对照及八轮读数据。 | [全一索引](experiments/E2_column_chain/03_Functional/FUNCTIONAL_EVIDENCE.md) · [混合权重](experiments/E2_column_chain/03_Functional/mixed_weight/RESULT_BRIEF.md) · [八轮读取](experiments/E2_column_chain/04_Continuous_Read/RESULT_BRIEF.md) |
| 4×4 独立及共享 SE | 用户与 ChatGPT 报告独立驱动的五个 E3.1 工况全部通过。E3.2a 的两档共享 SE 行源及支路观测具备机械 QA。 | [独立驱动](experiments/E3_local_array/01_Independent_Drive/RESULT_BRIEF.md) · [共享 SE](experiments/E3_local_array/02_Shared_SE/RESULT_BRIEF.md) |
| 4JJ、5JJ 的 1×4 共享 SE | P1/P2 与静默对照保留各自实际 PWL；同为 420 µA 的 P1 工况使用不同脉宽。 | [4JJ/5JJ 基准](experiments/E3_local_array/04_SE_Only_Shared_Row/01_Baseline/RESULT_BRIEF.md) |
| SE 输入网络单变量优化 | 用户与 ChatGPT 报告七种候选均通过其四个 P2 工况。复核摘要记录了 L2 的均流趋势、J2/D1 的源供能与延迟折衷、R1 的供能代价。 | [单变量](experiments/E3_local_array/04_SE_Only_Shared_Row/02_Input_Network_Optimization/RESULT_BRIEF.md) |
| C1/C2/C3 联合优化 | 用户与 ChatGPT 报告三种候选均通过四个 P2 工况，C1/C2 保留较低 SE 源供能特征，C3 平台段均流表现突出。 | [联合优化](experiments/E3_local_array/04_SE_Only_Shared_Row/03_Combined_Optimization/RESULT_BRIEF.md) |
| 共享 SE 电流裕量 | 用户与 ChatGPT 报告五种结构在 440、460 µA 的五个权重均通过，420 µA 报告 12 个漏读。 | [裕量结果与逐例清单](experiments/E3_local_array/04_SE_Only_Shared_Row/04_Current_Margin/RESULT_BRIEF.md) |
| 连续读取与重复写入后读取 | 用户与 ChatGPT 报告 V9 5JJ、C1、C2 的 30 个连续读、6 个重复改写工况均通过各自测试。 | [连续读取](experiments/E3_local_array/04_SE_Only_Shared_Row/05_Continuous_Read/RESULT_BRIEF.md) · [重复改写](experiments/E3_local_array/04_SE_Only_Shared_Row/06_Repeated_Write_Read/RESULT_BRIEF.md) |
| 5JJ 单元读取裕量 | 用户与 ChatGPT 报告原始 V9 5JJ 在 1/5/1 ps 的 105、110、115、120、125、130 µA 离散点正确读取。100 µA 的 W=1 漏读和 7 ps 保持时高电流重复输出见下。 | [原始 5JJ 单元裕量](experiments/E1_weight_resident/05_5JJ_SE_Only_Margin/01_Baseline/RESULT_BRIEF.md) |
| 优化前后单元对照 | 16 个 C1/C2 工况与 8 个匹配的原始 V9 5JJ 参考已逐例关联。机械 QA 齐全，人工逐工况对照结论及本批云端归档见资产索引的待办状态。 | [C1/C2 单元对照](experiments/E1_weight_resident/05_5JJ_SE_Only_Margin/02_Optimized_Comparison/RESULT_BRIEF.md) |
| 最终结构筛选 | 90 个工况包含 55 个新运行和 35 个历史引用，机械证据已齐备。用户选定 C2 作为当前设计基准；逐工况最终科研判位表与架构集成结论仍待登记。 | [90 组最终索引](experiments/E3_local_array/04_SE_Only_Shared_Row/07_Final_Selection/RESULT_BRIEF.md) |

## 异常与边界证据

- 原始 V9 5JJ 单元在 100 µA、5 ps 保持、W=1 的漏读来自用户与 ChatGPT 的复核。125、130 µA、7 ps 保持的重复输出也来自该复核。保留两个高电流点的 W=0/1 配对原始波形。可在逐运行表中用 `SEA125_SEH7`、`SEA130_SEH7` 找到四个对照。 [100 µA W=1 运行清单](runs/E1_GATING_5JJ_W1_WL0_SE1_WLA100_SEA100_SEH5_SESRC_A01/manifest.json) · [原始 5JJ 单元索引](experiments/E1_weight_resident/05_5JJ_SE_Only_Margin/01_Baseline/RESULT_BRIEF.md)
- 420 µA 的 12 个报告漏读位于上一轮 1×4 电流裕量，V9、L2、C1、C2、C3 的 W1000 与 W1100，以及 C1、C2 的 W1110。按 `SE420` 与权重筛选可以定位原始数据。 [逐例工况](experiments/E3_local_array/04_SE_Only_Shared_Row/04_Current_Margin/RESULT_BRIEF.md)
- 最终筛选在 480、500、520 µA 的 45 个工况完整保留，包含三版本的 W0000 与其配对非零权重。高电流疑似误读的具体运行 ID 与判位仍待人工登记。 [高电流行及 Drive 证据](experiments/E3_local_array/04_SE_Only_Shared_Row/07_Final_Selection/RESULT_BRIEF.md)
- 10 个历史 420 µA 的 P1 工况因 9 ps 保持时间与最终筛选的 5 ps 不同而排除出复用集合。历史 1×4 探针清单的 role 实例描述曾发现不一致，实际 signal、端点及单位已有机械核对。审计记录可以定位原文件。 [历史复用差异](experiments/E3_local_array/04_SE_Only_Shared_Row/07_Final_Selection/analysis/historical_reuse_qa.json) · [探针角色审计](experiments/E3_local_array/04_SE_Only_Shared_Row/04_Current_Margin/analysis/probe_role_audit.json)
- 重复改写的六个原始 CSV 末样点为 1049.98 ps，登记 STOP 为 1050 ps。逐例存盘信息按实际结果保留。 [重复改写采样记录](experiments/E3_local_array/04_SE_Only_Shared_Row/06_Repeated_Write_Read/RESULT_BRIEF.md)

| 证据维度 | 现阶段可引用的范围 | 待确认项 |
| --- | --- | --- |
| 工作电流 | 已测离散电流、脉宽、模式及权重 | 严格连续裕量与真实驱动下的工艺和时序裕量 |
| 能耗 | 对应 fixture 的 SE 源供能摘要 | 包含偏置、写入、QB、规约及控制的完整能耗 |
| 器件开销 | 网表中 BVM 的 4 或 5 个 JJ 及其他元件数量 | 版图单元面积、互连、偏置和端口布线开销 |
| 激励 | 现有 JoSIM 理想电流源及冻结负载 | 真实电流源输出阻抗、带宽、写入共享及半选问题 |
| QA 与科学复核 | 原始文件、运行记录、PWL、时间网格与归档 QA | 独立判位、事件证据、系统闭合及可发表量化指标 |

## 当前架构路线

研究重心转为完整超导数字存内计算架构。执行原则为**架构优先、需求驱动、电路适配、跨层协同**。BVM 核心参数扫描、JS1/JS2 与 QB 优化、新增 SE 网络候选、精细读取裕量和极限频率探索进入阶段性暂停。完整架构暴露具体瓶颈时，由用户决定对应优化的重新授权。

1. 共享 WL/BL 写入及半选干扰。
2. 完整 4×4 CIM Local。
3. SFQ 脉冲汇集与 T1 规约。
4. 位串行计算与移位累加。
5. CIM Core 及完整体系结构。
6. 以真实电路参数进行架构模拟和性能评估。

下一阶段的电路实现须按用户授权另行登记。 [项目交接](../../../docs/HANDOVER.md) · [当前项目任务入口](../../../memory/project-todo.md)
