# C2 2×4 选择写与半选保持

> This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

授权及实际基准 HEAD 为 ff26100972f006d67c387f09d4e869f2d275850f。experiment_risk_level 为 NORMAL，scientific_review_authorization 为 NOT_GRANTED。只执行 experiment.yaml 的八个 A01。源身份以 BVM_STAGE_BASELINE.yaml 为准，正式 C2 取自 circuits/bvm/bvm_cell_0923_v9_bse_c2.cir。核验三份 SHA-256，保持模型 include 在两份子电路之前。

- 2 行各有 WL 和 SE 节点，4 列各有 BL 节点，合计 8 个理想行列总源。每格 SL 仅接本格 QB 输入，每个 QB OUT 独立接 2 Ω。所有总线常连接。源电流的正方向为地→总线，支路取电阻网表正方向。
- 15 ps 全阵列物理初始化。写 1 使用 WL +400 µA、BL +200 µA，写 0 同时反极性，1/9/1 ps。选择写每次仅激活一个行源和一个列源，SE 源静默。读回仅激活对应行 SE 460 µA，1/5/1 ps。每个脉冲显式归零，空闲源给定零电流。
- A、B、C、D 依次为 R0C0、R0C1、R1C0、R1C1。位图按 R0/R1、各行 C0→C3 表示。短组在 115 ps 留空或写 A，215/315 ps 读回，STOP 415 ps。长组的七次写从 115 至 715 ps 间隔 100 ps，815/915 ps 读回，STOP 1015 ps。DT 0.01 ps，保存从 0 ps 开始。预期状态只由登记操作推导。
- 各运行 event_schedule.json 给出逐事件的写读对象、驱动、期望位图和窗口，空闲总源默认 0。操作前窗 [t−15,t−5)、后窗 [t+40,t+80)、读窗 [t,t+100)；启动窗 [0,10) 记录初始值。按每个窗口内实际存盘样本等权计算 8 路 L_M2 的均值、最小值、最大值，绑定 raw 哈希与列名。检查每个总源的实际 PWL，绝对误差容差 1 nA。各总线 KCL 记录总源注入减各相应支路之和的绝对残差最大值（A），供机械核对。
- 264 个探针加时间列。每条总线测源电流及对地电压；8 格沿用 C2 重复写读探针并补齐 SL 电压、QB 三结电压与输入电流。外部层级端点与单位登记在 probe_manifest.csv。本地三份独立交互 HTML 按 plot_panels.json 聚焦存储、总线和读出。原始相位为 rad，图按 rad/(2π) 显示。图的 spot-check 相对容差 1e-12、绝对容差 1e-18。
- 对照已有独立 WL/BL 的 C2 共享 SE 写零和写一配置及其探针方向，参考 ID、哈希见 experiment.yaml。新共享拓扑的实际状态全部留待审阅。查看每次读窗内的 QB 相位变化，并对照同窗 OUT 电压与其他行。短组与长组的读回时刻分别登记。
- 机械检查覆盖 solver 状态、网格、有限值、源/端点、事件窗口、raw/图表/源哈希。网格核对使用固定 JoSIM 的 simsize 截断和输出打印时钟。RAW_ANALYSIS_ONLY 仅含总清单及每例 raw、探针清单和运行清单；源码和描述性表格进入 Git，保留原位 HTML，Drive 回执私有。scientific interpretation = NOT PERFORMED；unauthorized follow-up = none。
