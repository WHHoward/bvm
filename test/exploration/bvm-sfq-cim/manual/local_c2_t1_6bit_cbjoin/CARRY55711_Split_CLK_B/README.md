# CARRY55711 方案 B 分级时钟

基底为 `ae7ab05af8e45c297fe929ee510bb59f011b7f17`，实际输入为 `8fceafbb358a954e3e399844df5be2e183a08d80`。每组只装载一次，步长 0.01 ps，终点为末轮 SE 槽起点后 160 ps。R1、R4 各五轮，M3 按最高位优先执行四轮。R4 第三轮 SE 静默，六路时钟照常触发。

B0～B3 和 B4～B5 分别在 SE 槽起点后 70 和 85 ps 触发。每位 SUM 窗从本位 CLK_RAW 到下轮同位 CLK_RAW，末轮至终点。窗口左闭右开。调度表按位登记，不截取原波形。Timing 探针含 CLK_RAW_B0 和六路实际 CLK。触发时刻取自激励，实际到达波形见 CSV。

| 工况 | 分位观察窗 | B0～B3 触发 ps | B4～B5 触发 ps | 运行目录 | 本地图 |
|---|---|---|---|---|---|
| [R1_T100](R1_T100/README.md) | [调度表](R1_T100/read_schedule.csv) | 335,435,535,635,735 | 350,450,550,650,750 | [20261216_172332_9y9QDs](R1_T100/results/20261216_172332_9y9QDs/) | [控制](R1_T100/results/20261216_172332_9y9QDs/control.html) · [T1 输入](R1_T100/results/20261216_172332_9y9QDs/t1_in.html) · [六位 SUM](R1_T100/results/20261216_172332_9y9QDs/res.html) |
| [R1_T090](R1_T090/README.md) | [调度表](R1_T090/read_schedule.csv) | 335,425,515,605,695 | 350,440,530,620,710 | [20261216_172332_yErAuD](R1_T090/results/20261216_172332_yErAuD/) | [控制](R1_T090/results/20261216_172332_yErAuD/control.html) · [T1 输入](R1_T090/results/20261216_172332_yErAuD/t1_in.html) · [六位 SUM](R1_T090/results/20261216_172332_yErAuD/res.html) |
| [R4_T100](R4_T100/README.md) | [调度表](R4_T100/read_schedule.csv) | 335,435,535,635,735 | 350,450,550,650,750 | [20261216_172345_YfWlOV](R4_T100/results/20261216_172345_YfWlOV/) | [控制](R4_T100/results/20261216_172345_YfWlOV/control.html) · [T1 输入](R4_T100/results/20261216_172345_YfWlOV/t1_in.html) · [六位 SUM](R4_T100/results/20261216_172345_YfWlOV/res.html) |
| [R4_T090](R4_T090/README.md) | [调度表](R4_T090/read_schedule.csv) | 335,425,515,605,695 | 350,440,530,620,710 | [20261216_172345_okqBRK](R4_T090/results/20261216_172345_okqBRK/) | [控制](R4_T090/results/20261216_172345_okqBRK/control.html) · [T1 输入](R4_T090/results/20261216_172345_okqBRK/t1_in.html) · [六位 SUM](R4_T090/results/20261216_172345_okqBRK/res.html) |
| [M3_T100](M3_T100/README.md) | [调度表](M3_T100/read_schedule.csv) | 335,435,535,635 | 350,450,550,650 | [20261216_172402_IMznCH](M3_T100/results/20261216_172402_IMznCH/) | [控制](M3_T100/results/20261216_172402_IMznCH/control.html) · [T1 输入](M3_T100/results/20261216_172402_IMznCH/t1_in.html) · [六位 SUM](M3_T100/results/20261216_172402_IMznCH/res.html) |
| [M3_T090](M3_T090/README.md) | [调度表](M3_T090/read_schedule.csv) | 335,425,515,605 | 350,440,530,620 | [20261216_172402_GnGNgb](M3_T090/results/20261216_172402_GnGNgb/) | [控制](M3_T090/results/20261216_172402_GnGNgb/control.html) · [T1 输入](M3_T090/results/20261216_172402_GnGNgb/t1_in.html) · [六位 SUM](M3_T090/results/20261216_172402_GnGNgb/res.html) |

六组 JoSIM 和绘图均正常退出，时间递增、数值有限。原始采样范围和行数见下表，各组在 0.17 至 0.19 ps 之间有一次 0.02 ps 采样间隔，保留原始时间戳，不补点。功能待人工判读。

| 工况 | 行数 | 列数 | 首末时刻 (ps) |
|---|---:|---:|---|
| R1_T100 | 82499 | 92 | 0.0 – 824.99 |
| R1_T090 | 78499 | 92 | 0.0 – 784.99 |
| R4_T100 | 82499 | 92 | 0.0 – 824.99 |
| R4_T090 | 78499 | 92 | 0.0 – 784.99 |
| M3_T100 | 72499 | 92 | 0.0 – 724.99 |
| M3_T090 | 69499 | 92 | 0.0 – 694.99 |

[逐组输入、运行和哈希索引](RUN_INDEX.csv)。所有索引路径相对于父目录 local_c2_t1_6bit_cbjoin。每个 raw.csv 保留全程实存采样，每个本地结果目录包含六张经典图。每个 Drive ZIP 唯一成员为 raw.csv。
