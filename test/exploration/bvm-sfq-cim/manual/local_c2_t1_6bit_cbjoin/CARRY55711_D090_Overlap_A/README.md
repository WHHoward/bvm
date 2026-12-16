# CARRY55711 方案 A 重叠计算

本批以 c773de9e6f6410dafc347a8d774e275f73f33767 为基准，实际输入提交为 `bc4b30d1d078aedf96f72890813b34916e3353e3`。D 指 SE 时槽起点到 CLK_RAW 触发源起点的时间差。D 固定 90 ps，名义步长 0.01 ps。每组一次连续求解，权重只装载一次。

R1 的目标权重为 1111/1111/1111/1111，五轮均选 1111。R4 为 0111/1111/0001/0011，依次选 1111、1000、0000、0111、1111。行内为 C0→C3，X 为 R0→R3。数据窗为 [SE, SE+T)，SUM 观察窗为 [本轮 CLK_RAW, 下轮 CLK_RAW)，最后一轮延续至 905、865、825 ps。末轮各保留 70 ps 输出观察时间。实际 CLK_B0～B5 均保留，跨 SE 的输出仍按时钟观察。第三轮 R4 的四条 SE 为零，六位 T1 仍触发。登记预期只作参考。

| 工况 | 读槽与预期 | 五轮 CLK_RAW 起点（ps） | run ID / 原始数据与六页图 | 直接查看 |
|---|---|---|---|---|
| [R1_D090_T120](R1_D090_T120/README.md) | [调度表](R1_D090_T120/read_schedule.csv) | 355,475,595,715,835 | [20261216_164806_f5NSz1](R1_D090_T120/results/20261216_164806_f5NSz1/) | [控制](R1_D090_T120/results/20261216_164806_f5NSz1/control.html) · [T1 输入](R1_D090_T120/results/20261216_164806_f5NSz1/t1_in.html) · [六位 SUM](R1_D090_T120/results/20261216_164806_f5NSz1/res.html) |
| [R1_D090_T110](R1_D090_T110/README.md) | [调度表](R1_D090_T110/read_schedule.csv) | 355,465,575,685,795 | [20261216_164806_YYZxJF](R1_D090_T110/results/20261216_164806_YYZxJF/) | [控制](R1_D090_T110/results/20261216_164806_YYZxJF/control.html) · [T1 输入](R1_D090_T110/results/20261216_164806_YYZxJF/t1_in.html) · [六位 SUM](R1_D090_T110/results/20261216_164806_YYZxJF/res.html) |
| [R1_D090_T100](R1_D090_T100/README.md) | [调度表](R1_D090_T100/read_schedule.csv) | 355,455,555,655,755 | [20261216_164824_RTrHR0](R1_D090_T100/results/20261216_164824_RTrHR0/) | [控制](R1_D090_T100/results/20261216_164824_RTrHR0/control.html) · [T1 输入](R1_D090_T100/results/20261216_164824_RTrHR0/t1_in.html) · [六位 SUM](R1_D090_T100/results/20261216_164824_RTrHR0/res.html) |
| [R4_D090_T120](R4_D090_T120/README.md) | [调度表](R4_D090_T120/read_schedule.csv) | 355,475,595,715,835 | [20261216_164824_vWhVOB](R4_D090_T120/results/20261216_164824_vWhVOB/) | [控制](R4_D090_T120/results/20261216_164824_vWhVOB/control.html) · [T1 输入](R4_D090_T120/results/20261216_164824_vWhVOB/t1_in.html) · [六位 SUM](R4_D090_T120/results/20261216_164824_vWhVOB/res.html) |
| [R4_D090_T110](R4_D090_T110/README.md) | [调度表](R4_D090_T110/read_schedule.csv) | 355,465,575,685,795 | [20261216_164839_qtP2nA](R4_D090_T110/results/20261216_164839_qtP2nA/) | [控制](R4_D090_T110/results/20261216_164839_qtP2nA/control.html) · [T1 输入](R4_D090_T110/results/20261216_164839_qtP2nA/t1_in.html) · [六位 SUM](R4_D090_T110/results/20261216_164839_qtP2nA/res.html) |
| [R4_D090_T100](R4_D090_T100/README.md) | [调度表](R4_D090_T100/read_schedule.csv) | 355,455,555,655,755 | [20261216_164841_v0TZnj](R4_D090_T100/results/20261216_164841_v0TZnj/) | [控制](R4_D090_T100/results/20261216_164841_v0TZnj/control.html) · [T1 输入](R4_D090_T100/results/20261216_164841_v0TZnj/t1_in.html) · [六位 SUM](R4_D090_T100/results/20261216_164841_v0TZnj/res.html) |

六组 JoSIM 和绘图均正常退出，时间递增、数值有限。原始采样范围和行数见下表，各组在 0.17 至 0.19 ps 之间有一次 0.02 ps 采样间隔，保留原始时间戳，不补点。功能待人工判读。

| 工况 | 行数 | 列数 | 首末时刻 (ps) |
|---|---:|---:|---|
| R1_D090_T120 | 90499 | 92 | 0.0 – 904.99 |
| R1_D090_T110 | 86499 | 92 | 0.0 – 864.99 |
| R1_D090_T100 | 82499 | 92 | 0.0 – 824.99 |
| R4_D090_T120 | 90499 | 92 | 0.0 – 904.99 |
| R4_D090_T110 | 86499 | 92 | 0.0 – 864.99 |
| R4_D090_T100 | 82499 | 92 | 0.0 – 824.99 |

[逐组输入、运行和哈希索引](RUN_INDEX.csv)。所有索引路径相对于父目录 local_c2_t1_6bit_cbjoin。每个 raw.csv 保留全程实存采样，每个本地结果目录包含六张经典图。每个 Drive ZIP 唯一成员为 raw.csv。
