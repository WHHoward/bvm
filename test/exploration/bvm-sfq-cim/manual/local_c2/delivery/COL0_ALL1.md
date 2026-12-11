# C0 同列归并：J1211 与 J1221

[完整运行索引、CSV/ZIP 字节数与 SHA-256](COL0_ALL1_RUNS.csv)。原六组的实际输入提交为 `994bc3cb18b8c3260be9e8901d4d8b3de687753b`，每组运行记录均比对了输入快照和该提交中的文件哈希。

四行目标权重均为 1000（C0→C3）。BL_C0 在 65、115、165、215 ps 写 1，读取起点为 265 ps，选中行各用 480 µA。J1221 在四列的 MERGE_2 和 XCB_2 之间各增加一个 sJTL。下表列数包含时间列，预期仅为登记值。

| 拓扑 | 输入 R0→R3 | 预期 C0→C3 | run ID / 本地 CSV 和 HTML | 列数 | 来源与传播 |
|---|---|---|---|---:|---|
| J1211 | 0010 | (1,0,0,0) | [20261211_105037_ZZ0CJL](../COL0_ALL1_R2_J1211/results/20261211_105037_ZZ0CJL/) | 95 | [两路来源](../COL0_ALL1_R2_J1211/results/20261211_105037_ZZ0CJL/bvm_sources.html) · [C0 链](../COL0_ALL1_R2_J1211/results/20261211_105037_ZZ0CJL/local_path_C0.html) · [四列输出](../COL0_ALL1_R2_J1211/results/20261211_105037_ZZ0CJL/res.html) |
| J1211 | 0001 | (1,0,0,0) | [20261211_105044_TV6Ntk](../COL0_ALL1_R3_J1211/results/20261211_105044_TV6Ntk/) | 95 | [两路来源](../COL0_ALL1_R3_J1211/results/20261211_105044_TV6Ntk/bvm_sources.html) · [C0 链](../COL0_ALL1_R3_J1211/results/20261211_105044_TV6Ntk/local_path_C0.html) · [四列输出](../COL0_ALL1_R3_J1211/results/20261211_105044_TV6Ntk/res.html) |
| J1211 | 0011 | (2,0,0,0) | [20261211_105053_wtBc8F](../COL0_ALL1_R23_J1211/results/20261211_105053_wtBc8F/) | 95 | [两路来源](../COL0_ALL1_R23_J1211/results/20261211_105053_wtBc8F/bvm_sources.html) · [C0 链](../COL0_ALL1_R23_J1211/results/20261211_105053_wtBc8F/local_path_C0.html) · [四列输出](../COL0_ALL1_R23_J1211/results/20261211_105053_wtBc8F/res.html) |
| J1221 | 0010 | (1,0,0,0) | [20261211_105100_BQsuSn](../COL0_ALL1_R2_J1221/results/20261211_105100_BQsuSn/) | 96 | [两路来源](../COL0_ALL1_R2_J1221/results/20261211_105100_BQsuSn/bvm_sources.html) · [C0 链](../COL0_ALL1_R2_J1221/results/20261211_105100_BQsuSn/local_path_C0.html) · [四列输出](../COL0_ALL1_R2_J1221/results/20261211_105100_BQsuSn/res.html) |
| J1221 | 0001 | (1,0,0,0) | [20261211_105106_RwIWJl](../COL0_ALL1_R3_J1221/results/20261211_105106_RwIWJl/) | 96 | [两路来源](../COL0_ALL1_R3_J1221/results/20261211_105106_RwIWJl/bvm_sources.html) · [C0 链](../COL0_ALL1_R3_J1221/results/20261211_105106_RwIWJl/local_path_C0.html) · [四列输出](../COL0_ALL1_R3_J1221/results/20261211_105106_RwIWJl/res.html) |
| J1221 | 0011 | (2,0,0,0) | [20261211_105113_7uIq7f](../COL0_ALL1_R23_J1221/results/20261211_105113_7uIq7f/) | 96 | [两路来源](../COL0_ALL1_R23_J1221/results/20261211_105113_7uIq7f/bvm_sources.html) · [C0 链](../COL0_ALL1_R23_J1221/results/20261211_105113_7uIq7f/local_path_C0.html) · [四列输出](../COL0_ALL1_R23_J1221/results/20261211_105113_7uIq7f/res.html) |

每组只执行一次，求解与绘图退出码均为 0。全部文件保留 34,999 个实存样点，时间严格递增，起止为 0–349.99 ps。所有值有限，0.17→0.19 ps 处保留求解器原生存盘间隔。Drive 每个 ZIP 仅含一个 raw.csv；解压 SHA-256 与对应原文件一致。

## 三项与四项归并补测

本批实际输入提交为 `5b877d4b518db4a367e785353991ac300a832435`。每组求解与绘图退出码均为 0。每份原始 CSV 有 34,999 个实存样点（0–349.99 ps）；J1211 为 113 列，J1221 为 114 列。每份 ZIP 仅含 raw.csv。36 页 HTML 保存在本地。

| case | X（R0→R3） | 登记预期（C0→C3） | run ID / 本地目录 | 来源与路径 |
|---|---|---|---|---|
| [COL0_ALL1_R123_J1211](../COL0_ALL1_R123_J1211/README.md) | 0111 | (3,0,0,0) | [20261211_113213_uBBHC1](../COL0_ALL1_R123_J1211/results/20261211_113213_uBBHC1/) | [R0C0](../COL0_ALL1_R123_J1211/results/20261211_113213_uBBHC1/cell_R0C0.html) · [R1C0](../COL0_ALL1_R123_J1211/results/20261211_113213_uBBHC1/cell_R1C0.html) · [C0 路径](../COL0_ALL1_R123_J1211/results/20261211_113213_uBBHC1/local_path_C0.html) · [四列输出](../COL0_ALL1_R123_J1211/results/20261211_113213_uBBHC1/res.html) |
| [COL0_ALL1_R0123_J1211](../COL0_ALL1_R0123_J1211/README.md) | 1111 | (4,0,0,0) | [20261211_113235_mTqR5b](../COL0_ALL1_R0123_J1211/results/20261211_113235_mTqR5b/) | [R0C0](../COL0_ALL1_R0123_J1211/results/20261211_113235_mTqR5b/cell_R0C0.html) · [R1C0](../COL0_ALL1_R0123_J1211/results/20261211_113235_mTqR5b/cell_R1C0.html) · [C0 路径](../COL0_ALL1_R0123_J1211/results/20261211_113235_mTqR5b/local_path_C0.html) · [四列输出](../COL0_ALL1_R0123_J1211/results/20261211_113235_mTqR5b/res.html) |
| [COL0_ALL1_R123_J1221](../COL0_ALL1_R123_J1221/README.md) | 0111 | (3,0,0,0) | [20261211_113223_1NSjUK](../COL0_ALL1_R123_J1221/results/20261211_113223_1NSjUK/) | [R0C0](../COL0_ALL1_R123_J1221/results/20261211_113223_1NSjUK/cell_R0C0.html) · [R1C0](../COL0_ALL1_R123_J1221/results/20261211_113223_1NSjUK/cell_R1C0.html) · [C0 路径](../COL0_ALL1_R123_J1221/results/20261211_113223_1NSjUK/local_path_C0.html) · [四列输出](../COL0_ALL1_R123_J1221/results/20261211_113223_1NSjUK/res.html) |
| [COL0_ALL1_R0123_J1221](../COL0_ALL1_R0123_J1221/README.md) | 1111 | (4,0,0,0) | [20261211_113245_y6CtG0](../COL0_ALL1_R0123_J1221/results/20261211_113245_y6CtG0/) | [R0C0](../COL0_ALL1_R0123_J1221/results/20261211_113245_y6CtG0/cell_R0C0.html) · [R1C0](../COL0_ALL1_R0123_J1221/results/20261211_113245_y6CtG0/cell_R1C0.html) · [C0 路径](../COL0_ALL1_R0123_J1221/results/20261211_113245_y6CtG0/local_path_C0.html) · [四列输出](../COL0_ALL1_R0123_J1221/results/20261211_113245_y6CtG0/res.html) |
