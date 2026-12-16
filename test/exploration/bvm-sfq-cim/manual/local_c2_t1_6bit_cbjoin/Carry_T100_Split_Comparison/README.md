# 分级时钟 Carry 对照

基底为 `7f179a98703a883106675ed9afcef3123a2f1bae`，实际输入为 `b20dadaba90de4ad9ce6f136fef4a051307acfb4`。每组只装载一次，步长 0.01 ps，终点为末轮 SE 槽起点后 160 ps。T=100 ps，五轮。55711 补 R3。55611 仅将 B3 从七级改为六级，54711 仅将 B2 从五级改为四级。R3 为 W05，权重 0001/0011/0111/1111。R3、R4 第三轮 SE 静默，六路时钟照常触发。

55711 的 [R1](../CARRY55711_Split_CLK_B/R1_T100/README.md) 和 [R4](../CARRY55711_Split_CLK_B/R4_T100/README.md) 引用上一批 T100 记录，本批未重复求解。

B0～B3 和 B4～B5 分别在 SE 槽起点后 70 和 85 ps 触发。每位 SUM 窗从本位 CLK_RAW 到下轮同位 CLK_RAW，末轮至终点。窗口左闭右开。调度表按位登记，不截取原波形。Timing 探针含 CLK_RAW_B0 和六路实际 CLK。触发时刻取自激励，实际到达波形见 CSV。

| 工况 | 分位观察窗 | B0～B3 触发 ps | B4～B5 触发 ps | 运行目录 | 本地图 |
|---|---|---|---|---|---|
| [C55711_R3](C55711_R3/README.md) | [调度表](C55711_R3/read_schedule.csv) | 335,435,535,635,735 | 350,450,550,650,750 | [20261216_175105_Ktisjj](C55711_R3/results/20261216_175105_Ktisjj/) | [控制](C55711_R3/results/20261216_175105_Ktisjj/control.html) · [T1 输入](C55711_R3/results/20261216_175105_Ktisjj/t1_in.html) · [六位 SUM](C55711_R3/results/20261216_175105_Ktisjj/res.html) |
| [C55611_R1](C55611_R1/README.md) | [调度表](C55611_R1/read_schedule.csv) | 335,435,535,635,735 | 350,450,550,650,750 | [20261216_175105_VVXH6r](C55611_R1/results/20261216_175105_VVXH6r/) | [控制](C55611_R1/results/20261216_175105_VVXH6r/control.html) · [T1 输入](C55611_R1/results/20261216_175105_VVXH6r/t1_in.html) · [六位 SUM](C55611_R1/results/20261216_175105_VVXH6r/res.html) |
| [C55611_R3](C55611_R3/README.md) | [调度表](C55611_R3/read_schedule.csv) | 335,435,535,635,735 | 350,450,550,650,750 | [20261216_175120_70GICC](C55611_R3/results/20261216_175120_70GICC/) | [控制](C55611_R3/results/20261216_175120_70GICC/control.html) · [T1 输入](C55611_R3/results/20261216_175120_70GICC/t1_in.html) · [六位 SUM](C55611_R3/results/20261216_175120_70GICC/res.html) |
| [C55611_R4](C55611_R4/README.md) | [调度表](C55611_R4/read_schedule.csv) | 335,435,535,635,735 | 350,450,550,650,750 | [20261216_175120_Q0LVbO](C55611_R4/results/20261216_175120_Q0LVbO/) | [控制](C55611_R4/results/20261216_175120_Q0LVbO/control.html) · [T1 输入](C55611_R4/results/20261216_175120_Q0LVbO/t1_in.html) · [六位 SUM](C55611_R4/results/20261216_175120_Q0LVbO/res.html) |
| [C54711_R1](C54711_R1/README.md) | [调度表](C54711_R1/read_schedule.csv) | 335,435,535,635,735 | 350,450,550,650,750 | [20261216_175138_pF58v0](C54711_R1/results/20261216_175138_pF58v0/) | [控制](C54711_R1/results/20261216_175138_pF58v0/control.html) · [T1 输入](C54711_R1/results/20261216_175138_pF58v0/t1_in.html) · [六位 SUM](C54711_R1/results/20261216_175138_pF58v0/res.html) |
| [C54711_R3](C54711_R3/README.md) | [调度表](C54711_R3/read_schedule.csv) | 335,435,535,635,735 | 350,450,550,650,750 | [20261216_175139_IFvReu](C54711_R3/results/20261216_175139_IFvReu/) | [控制](C54711_R3/results/20261216_175139_IFvReu/control.html) · [T1 输入](C54711_R3/results/20261216_175139_IFvReu/t1_in.html) · [六位 SUM](C54711_R3/results/20261216_175139_IFvReu/res.html) |
| [C54711_R4](C54711_R4/README.md) | [调度表](C54711_R4/read_schedule.csv) | 335,435,535,635,735 | 350,450,550,650,750 | [20261216_175153_hpWl6H](C54711_R4/results/20261216_175153_hpWl6H/) | [控制](C54711_R4/results/20261216_175153_hpWl6H/control.html) · [T1 输入](C54711_R4/results/20261216_175153_hpWl6H/t1_in.html) · [六位 SUM](C54711_R4/results/20261216_175153_hpWl6H/res.html) |

七组 JoSIM 和绘图均正常退出，时间递增、数值有限。原始采样范围和行数见下表，各组在 0.17 至 0.19 ps 之间有一次 0.02 ps 采样间隔，保留原始时间戳，不补点。功能待人工判读。

| 工况 | 行数 | 列数 | 首末时刻 (ps) |
|---|---:|---:|---|
| C55711_R3 | 82499 | 92 | 0.0 – 824.99 |
| C55611_R1 | 82499 | 92 | 0.0 – 824.99 |
| C55611_R3 | 82499 | 92 | 0.0 – 824.99 |
| C55611_R4 | 82499 | 92 | 0.0 – 824.99 |
| C54711_R1 | 82499 | 92 | 0.0 – 824.99 |
| C54711_R3 | 82499 | 92 | 0.0 – 824.99 |
| C54711_R4 | 82499 | 92 | 0.0 – 824.99 |

[逐组输入、运行和哈希索引](RUN_INDEX.csv)。所有索引路径相对于父目录 local_c2_t1_6bit_cbjoin。每个 raw.csv 保留全程实存采样，每个本地结果目录包含六张经典图。每个 Drive ZIP 唯一成员为 raw.csv。
