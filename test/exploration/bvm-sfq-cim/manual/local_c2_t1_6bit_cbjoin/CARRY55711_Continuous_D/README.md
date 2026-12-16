# CARRY55711 连续计算 D 对照

本批以 64acf3a1d82a4c2d7d10a27dde8cdd0b90ceb407 为基准，实际输入提交为 `4c85506848b39a412379daa1390a0c767f95132a`。D 指 SE 时槽起点到 CLK_RAW 触发源起点的时间差。每个工况是一次完整的 1280 ps 瞬态，名义步长 0.01 ps；间隔 T=200 ps。

R1 的目标权重为 1111/1111/1111/1111，五轮均选 1111。R4 为 0111/1111/0001/0011，依次选 1111、1000、0000、0111、1111。行内为 C0→C3，X 为 R0→R3。每轮从 SE 槽起点开始观察 200 ps，另有 [1265,1280) ps 收尾。第三轮 R4 的四条 SE 为零，六位 T1 仍触发。登记预期只作参考。

| 工况 | 读槽与预期 | 五轮 CLK_RAW 起点（ps） | run ID / 原始数据与六页图 | 直接查看 |
|---|---|---|---|---|
| [R1_D100](R1_D100/README.md) | [调度表](R1_D100/read_schedule.csv) | 365,565,765,965,1165 | [20261216_140325_DXO1SL](R1_D100/results/20261216_140325_DXO1SL/) | [控制](R1_D100/results/20261216_140325_DXO1SL/control.html) · [T1 输入](R1_D100/results/20261216_140325_DXO1SL/t1_in.html) · [六位 SUM](R1_D100/results/20261216_140325_DXO1SL/res.html) |
| [R1_D090](R1_D090/README.md) | [调度表](R1_D090/read_schedule.csv) | 355,555,755,955,1155 | [20261216_140325_PTTsO1](R1_D090/results/20261216_140325_PTTsO1/) | [控制](R1_D090/results/20261216_140325_PTTsO1/control.html) · [T1 输入](R1_D090/results/20261216_140325_PTTsO1/t1_in.html) · [六位 SUM](R1_D090/results/20261216_140325_PTTsO1/res.html) |
| [R1_D080](R1_D080/README.md) | [调度表](R1_D080/read_schedule.csv) | 345,545,745,945,1145 | [20261216_140355_YsdILD](R1_D080/results/20261216_140355_YsdILD/) | [控制](R1_D080/results/20261216_140355_YsdILD/control.html) · [T1 输入](R1_D080/results/20261216_140355_YsdILD/t1_in.html) · [六位 SUM](R1_D080/results/20261216_140355_YsdILD/res.html) |
| [R4_D100](R4_D100/README.md) | [调度表](R4_D100/read_schedule.csv) | 365,565,765,965,1165 | [20261216_140355_Ogumny](R4_D100/results/20261216_140355_Ogumny/) | [控制](R4_D100/results/20261216_140355_Ogumny/control.html) · [T1 输入](R4_D100/results/20261216_140355_Ogumny/t1_in.html) · [六位 SUM](R4_D100/results/20261216_140355_Ogumny/res.html) |
| [R4_D090](R4_D090/README.md) | [调度表](R4_D090/read_schedule.csv) | 355,555,755,955,1155 | [20261216_140428_qKlm9d](R4_D090/results/20261216_140428_qKlm9d/) | [控制](R4_D090/results/20261216_140428_qKlm9d/control.html) · [T1 输入](R4_D090/results/20261216_140428_qKlm9d/t1_in.html) · [六位 SUM](R4_D090/results/20261216_140428_qKlm9d/res.html) |
| [R4_D080](R4_D080/README.md) | [调度表](R4_D080/read_schedule.csv) | 345,545,745,945,1145 | [20261216_140428_supBd7](R4_D080/results/20261216_140428_supBd7/) | [控制](R4_D080/results/20261216_140428_supBd7/control.html) · [T1 输入](R4_D080/results/20261216_140428_supBd7/t1_in.html) · [六位 SUM](R4_D080/results/20261216_140428_supBd7/res.html) |

[逐组输入、运行和哈希索引](RUN_INDEX.csv)。所有索引路径相对于父目录 local_c2_t1_6bit_cbjoin。每个 raw.csv 保留全程实存采样，每个本地结果目录包含六张经典图。每个 Drive ZIP 唯一成员为 raw.csv。

## 采样与文件检查

六组求解和绘图退出码均为 0。每份 CSV 有 127,998 个数据行、158 列（含 time），时间严格递增，范围为 0 至 1279.98 ps，数值均有限。原始时间从 0.17 ps 跳至 0.19 ps，其余相邻点间隔为 0.01 ps。保留原记录，未补点或抽稀。逐页核对了 stacked 轨道名称、顺序、时间和数据。各工况的 `evidence/<run_id>/run_qa.json` 记录检查结果，`handoff/PACKAGE_QA.json` 记录 ZIP 校验。功能及各轮波形待人工判读。
