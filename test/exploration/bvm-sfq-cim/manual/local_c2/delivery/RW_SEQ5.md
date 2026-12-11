# J1221 权重一次装载、五轮连续读取

[CSV、ZIP 和哈希索引](RW_SEQ5_RUNS.csv)。本批实际输入提交为 `53245faa76e69a43d6c1b1d88b9f13a0a923c1b0`。两个工况各执行一次连续 .tran 0.01p 550p，完整保留从清零到收尾的原生时间轴。

| 工况及手动说明 | 实际 run ID / 结果目录 | 五轮 X（R0→R3） | 调度和本地波形 |
|---|---|---|---|
| [RW_CHECKER_SEQ5_T50_J1221](../RW_CHECKER_SEQ5_T50_J1221/README.md) | [20261211_144027_CQfwfU](../RW_CHECKER_SEQ5_T50_J1221/results/20261211_144027_CQfwfU/) | 1111,0101,1010,0000,1111 | [读取表](../RW_CHECKER_SEQ5_T50_J1221/evidence/20261211_144027_CQfwfU/read_schedule.csv) · [激励](../RW_CHECKER_SEQ5_T50_J1221/results/20261211_144027_CQfwfU/stimulus.html) · [储流](../RW_CHECKER_SEQ5_T50_J1221/results/20261211_144027_CQfwfU/weights.html) · [四列输出](../RW_CHECKER_SEQ5_T50_J1221/results/20261211_144027_CQfwfU/res.html) |
| [RW_ALL1_REPEAT5_T50_J1221](../RW_ALL1_REPEAT5_T50_J1221/README.md) | [20261211_144044_mxqgjR](../RW_ALL1_REPEAT5_T50_J1221/results/20261211_144044_mxqgjR/) | 1111,1111,1111,1111,1111 | [读取表](../RW_ALL1_REPEAT5_T50_J1221/evidence/20261211_144044_mxqgjR/read_schedule.csv) · [激励](../RW_ALL1_REPEAT5_T50_J1221/results/20261211_144044_mxqgjR/stimulus.html) · [储流](../RW_ALL1_REPEAT5_T50_J1221/results/20261211_144044_mxqgjR/weights.html) · [四列输出](../RW_ALL1_REPEAT5_T50_J1221/results/20261211_144044_mxqgjR/res.html) |

五轮均取 50 ps 左闭右开观察槽，起点 265、315、365、415、465 ps。[515,550) ps 为额外收尾观察段。棋盘第四槽 0000，四行源均静默。调度表中输出是理论预期。

两组的求解与绘图退出码均为 0，原始 CSV 各有 54,998 行、138 列，时间严格递增且全部数值有限。实际首末样点为 0 和 549.98 ps，两份原始时间轴均保留 0.17→0.19 ps 的 0.02 ps 存盘间隔。各组十份 stacked HTML 均来自整次运行；所有曲线与 CSV 全部实存样点已核对。每个 Drive ZIP 仅含本次 raw.csv。
