# CARRY55711 连续计算回归与 INT4 位平面

本批以 202606fff7346d1df983a01f6adfcd46f179cd16 为基准，实际输入提交为 `c8e669419e7ddc08505af8f36695c0fe58bf1957`。D 指 SE 时槽起点到 CLK_RAW 触发源起点的时间差。D 固定 90 ps，名义步长 0.01 ps。每组一次连续求解，权重只装载一次。

T 固定 140 ps。行内为 C0→C3，X 为 R0→R3。Part A 沿用 R2、R3 的五轮输入，终点 980 ps。Part B 按 bit 3 至 bit 0 顺序送入四轮，终点 840 ps。每组最后 15 ps 为收尾段。X 全零时仍触发六路 CLK。

| Part B | 输入向量 | 理论部分和 | 理论点积 |
|---|---|---|---|
| M1 | 15,15,15,15 | 60,60,60,60 | 900 |
| M2 | 13,9,4,1 | 20,22,0,35 | 283 |
| M3 | 15,10,5,3 | 29,22,41,34 | 436 |

仅采集各轮六位输出。点积仅作理论登记，电路未接移位累加器。

| 工况 | 读槽与预期 | CLK_RAW 起点（ps） | run ID / 原始数据与六页图 | 直接查看 |
|---|---|---|---|---|
| [R2_D090_T140](R2_D090_T140/README.md) | [调度表](R2_D090_T140/read_schedule.csv) | 355,495,635,775,915 | [20261216_150017_Rtz5Ab](R2_D090_T140/results/20261216_150017_Rtz5Ab/) | [控制](R2_D090_T140/results/20261216_150017_Rtz5Ab/control.html) · [T1 输入](R2_D090_T140/results/20261216_150017_Rtz5Ab/t1_in.html) · [六位 SUM](R2_D090_T140/results/20261216_150017_Rtz5Ab/res.html) |
| [R3_D090_T140](R3_D090_T140/README.md) | [调度表](R3_D090_T140/read_schedule.csv) | 355,495,635,775,915 | [20261216_150017_aQkvi2](R3_D090_T140/results/20261216_150017_aQkvi2/) | [控制](R3_D090_T140/results/20261216_150017_aQkvi2/control.html) · [T1 输入](R3_D090_T140/results/20261216_150017_aQkvi2/t1_in.html) · [六位 SUM](R3_D090_T140/results/20261216_150017_aQkvi2/res.html) |
| [M1](M1/README.md) | [调度表](M1/read_schedule.csv) | 355,495,635,775 | [20261216_150042_G8ERbc](M1/results/20261216_150042_G8ERbc/) | [控制](M1/results/20261216_150042_G8ERbc/control.html) · [T1 输入](M1/results/20261216_150042_G8ERbc/t1_in.html) · [六位 SUM](M1/results/20261216_150042_G8ERbc/res.html) |
| [M2](M2/README.md) | [调度表](M2/read_schedule.csv) | 355,495,635,775 | [20261216_150043_bymwYn](M2/results/20261216_150043_bymwYn/) | [控制](M2/results/20261216_150043_bymwYn/control.html) · [T1 输入](M2/results/20261216_150043_bymwYn/t1_in.html) · [六位 SUM](M2/results/20261216_150043_bymwYn/res.html) |
| [M3](M3/README.md) | [调度表](M3/read_schedule.csv) | 355,495,635,775 | [20261216_150104_Zh4uNj](M3/results/20261216_150104_Zh4uNj/) | [控制](M3/results/20261216_150104_Zh4uNj/control.html) · [T1 输入](M3/results/20261216_150104_Zh4uNj/t1_in.html) · [六位 SUM](M3/results/20261216_150104_Zh4uNj/res.html) |

五组 JoSIM 和绘图均正常退出，时间递增、数值有限。原始采样范围和行数见下表，各组在 0.17 至 0.19 ps 之间有一次 0.02 ps 采样间隔，保留原始时间戳，不补点。功能待人工判读。

| 工况 | 行数 | 列数 | 首末时刻 (ps) |
|---|---:|---:|---|
| R2_D090_T140 | 97998 | 158 | 0.0 – 979.98 |
| R3_D090_T140 | 97998 | 158 | 0.0 – 979.98 |
| M1 | 83999 | 158 | 0.0 – 839.99 |
| M2 | 83999 | 158 | 0.0 – 839.99 |
| M3 | 83999 | 158 | 0.0 – 839.99 |

[逐组输入、运行和哈希索引](RUN_INDEX.csv)。所有索引路径相对于父目录 local_c2_t1_6bit_cbjoin。每个 raw.csv 保留全程实存采样，每个本地结果目录包含六张经典图。每个 Drive ZIP 唯一成员为 raw.csv。
