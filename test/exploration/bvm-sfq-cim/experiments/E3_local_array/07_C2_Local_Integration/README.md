# C2 4×4 Local 列汇合链

[本地离线图集](index.html) · [事件、预期列计数和分析端 Y](EVENT_INDEX.csv) · [登记工况](experiment.yaml) · [运行结果索引](RESULT_BRIEF.md)

Drive 的 HTML review ZIP 解压后直接打开根目录 index.html。四份总览覆盖完整写读时间轴，U1、MIX 两份 C0 诊断页覆盖各自最后五个读窗，MIX 的存储图保留 [915,1215) ps 的全部样点及全排程的事件后摘要。点击事件表可定位；点击图例可隐藏曲线。时间单位 ps，电流 A，电压 V，相位 turn（原始 rad 除以 2π）。折线保留所示窗口全部存盘样点。表中的位图、列计数和 Y 为排程预期，OUT 面积来自实存波形。位权 1、2、4、8 对应 C0 至 C3，硬件输出边界为四列 OUT。

每个原始证据 ZIP 独立对应一次运行。解压后按 event、cell 或 column 关联下列表格；每个 run 的 manifest.json 定位不可变 raw。逐窗统计使用左闭右开区间和窗内第一、最后一个实存样点。

| 文件 | 内容 |
|---|---|
| programming.csv | 实际共享初始化及每次定点写入前后，16 格的 L_M2 窗均值、后窗极值、JM1/JM2 净相位变化及轨迹跨度 |
| cells.csv | 读窗内每格 QB BJ3、JM1/JM2 净相位和跨度，读前/后 L_M2 |
| columns.csv | 全窗零交叉分割的正、负面积，以及带符号总面积 / Φ₀；末级 CB 双相位、首末电压、末 5 ps 最大绝对电压、活动边界及标记 |
| excursions.csv | 连续超过 +10 µV 或低于 −10 µV 的活动段，包括首末样点、峰时、极性和该段面积（门限以下尾部计入全窗积分） |
| landmarks.csv | 按极性记录高度和突出度均至少 10 µV 的局部极值及同极性相邻间距；另列谷值低于两峰较小者一半的间距，作为可分辨电压特征定位 |
| probe_manifest.csv | 96 路探针的层级实例、端点、正方向和单位 |
| event_schedule.json | 各窗实际起止、激励源、目标位图及列计数 |
| RAW_ANALYSIS_HANDOFF_MANIFEST.json | 提交、成员路径、字节数和 SHA-256 |

CB BJ2 是串联结。相位、峰间距、活动段及电压面积均为描述量。多峰、双极性、跨边界和窗末残余保留供人工判读；未给定器件稳定性判据。JS1/JS2 两次或三次滑移差异继续登记为待解决项。

## 复核入口

平台 run.sh 与本阶段 configs/ 对应四份冻结输入。check_inputs.py 校验拓扑、探针与 PWL。scripts/local_measure.py、scripts/local_review.py（平台 scripts 目录）分别用于提取表格和生成离线页面。audit_output.py 独立核对实际 SE 波形、原始时间网格记录、逐窗数值和页面内全部波形数组。归档的 readback 校验按成员解压并核对原始 SHA-256。
