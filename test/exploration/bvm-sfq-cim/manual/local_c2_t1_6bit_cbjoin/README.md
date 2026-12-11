# C2 J1221 Local 与六位 T1：双 CB 支路汇合

B1～B3 的列末 CB 和前级 Carry CB 输出直接接到 T1_I_B1～B3。每条进位均保留一段 sJTL 后接一个 CB；三个共同输入节点各自只连接两个 CB 输出和一个 T1 输入引脚。B0 仍由 OUT_C0 直入，B4/B5 仅接前级进位。六条 CLK、T1 偏置、SUM 缓冲、B5 溢出链以及全部五组激励与前一批一致。按 15 ps 清零、65/115/165/215 ps 行写、265 ps 选行读、400 ps 六个时钟源同步触发、480 ps 停止。零权重组沿用仅 WL 正脉冲的行写槽位。

取自 [V9 实际网表](../../../sfq_clock_two_read_v1/final_runs/V9_analysis/deck.cir) 的是 CB 输出汇接原则。本轮 Carry 支路的 sJTL 数沿用本项目上轮固定值。六份默认图沿用 [V9 绘图脚本](../../../sfq_clock_two_read_v1/final_runs/V9_analysis/run.sh) 的 stacked 组织。

| HTML | 观察位置 |
|---|---|
| res.html | 六位缓冲 SUM，B0→B5 |
| bvm_res.html | 四列 LINK_3_Ci，Local 最后 sJTL 之后、末级 CB 之前 |
| t1_in.html | 六个 T1 实际总输入：OUT_C0，然后 T1_I_B1～B5 |
| carry.html | 六个 T1 原始 C 引脚 |
| t1_merge.html | 五条 CARRY_MID_Bi，Carry sJTL 之后、Carry CB 之前 |
| control.html | WL、BL、SE 行/列总源，再列 B0 时钟触发源和实际 CLK 引脚 |

[全部探针及端点](PROBE_MAP.csv) · [冻结输入源与哈希](SOURCE_MANIFEST.json)。六条实际 CLK、L9、内部 JJ 相位、末级 C_B5 及 OVF_OUT 均保留在 raw.csv 中。

## 运行与证据

实际求解输入提交为 `8308221098726c80550cdeecba9513ea0fdaed5b`。每个 case 一次求解。下表 Y 为理论登记值。

| 工况 | W | X | 理论 Y | run ID / 本地 CSV 与 HTML | 常用图 |
|---|---|---|---:|---|---|
| [ACC6_Y00_U0_X1111](ACC6_Y00_U0_X1111/README.md) | 0000/0000/0000/0000 | 1111 | 0 | [20261211_164617_cEbhTH](ACC6_Y00_U0_X1111/results/20261211_164617_cEbhTH/) | [Local](ACC6_Y00_U0_X1111/results/20261211_164617_cEbhTH/bvm_res.html) · [T1 输入](ACC6_Y00_U0_X1111/results/20261211_164617_cEbhTH/t1_in.html) · [六位 SUM](ACC6_Y00_U0_X1111/results/20261211_164617_cEbhTH/res.html) |
| [ACC6_Y15_ALL1_X1000](ACC6_Y15_ALL1_X1000/README.md) | 1111/1111/1111/1111 | 1000 | 15 | [20261211_164626_O58kyZ](ACC6_Y15_ALL1_X1000/results/20261211_164626_O58kyZ/) | [Local](ACC6_Y15_ALL1_X1000/results/20261211_164626_O58kyZ/bvm_res.html) · [T1 输入](ACC6_Y15_ALL1_X1000/results/20261211_164626_O58kyZ/t1_in.html) · [六位 SUM](ACC6_Y15_ALL1_X1000/results/20261211_164626_O58kyZ/res.html) |
| [ACC6_Y30_CHECKER_X1111](ACC6_Y30_CHECKER_X1111/README.md) | 1010/0101/1010/0101 | 1111 | 30 | [20261211_164635_bAWAXn](ACC6_Y30_CHECKER_X1111/results/20261211_164635_bAWAXn/) | [Local](ACC6_Y30_CHECKER_X1111/results/20261211_164635_bAWAXn/bvm_res.html) · [T1 输入](ACC6_Y30_CHECKER_X1111/results/20261211_164635_bAWAXn/t1_in.html) · [六位 SUM](ACC6_Y30_CHECKER_X1111/results/20261211_164635_bAWAXn/res.html) |
| [ACC6_Y49_STAIR_X1111](ACC6_Y49_STAIR_X1111/README.md) | 1111/0111/0011/0001 | 1111 | 49 | [20261211_164648_ThSrN5](ACC6_Y49_STAIR_X1111/results/20261211_164648_ThSrN5/) | [Local](ACC6_Y49_STAIR_X1111/results/20261211_164648_ThSrN5/bvm_res.html) · [T1 输入](ACC6_Y49_STAIR_X1111/results/20261211_164648_ThSrN5/t1_in.html) · [六位 SUM](ACC6_Y49_STAIR_X1111/results/20261211_164648_ThSrN5/res.html) |
| [ACC6_Y60_ALL1_X1111](ACC6_Y60_ALL1_X1111/README.md) | 1111/1111/1111/1111 | 1111 | 60 | [20261211_164658_rGkwCh](ACC6_Y60_ALL1_X1111/results/20261211_164658_rGkwCh/) | [Local](ACC6_Y60_ALL1_X1111/results/20261211_164658_rGkwCh/bvm_res.html) · [T1 输入](ACC6_Y60_ALL1_X1111/results/20261211_164658_rGkwCh/t1_in.html) · [六位 SUM](ACC6_Y60_ALL1_X1111/results/20261211_164658_rGkwCh/res.html) |

五组均退出 0，生成六个指定页面，所有轨道的完整采样与 raw 核对一致。每组 47,999 个样点、144 列，时间严格递增，实际范围 0–479.99 ps。各组的 raw 和 ZIP 字节数及 SHA-256 见[交付索引](RUN_INDEX.csv)。
