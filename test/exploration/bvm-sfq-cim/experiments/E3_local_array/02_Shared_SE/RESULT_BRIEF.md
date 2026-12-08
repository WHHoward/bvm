# E3.2a 共享行 SE 执行记录

八次 JoSIM 求解均退出 0，机械 QA 与四列 OUT 的 HTML 核对均通过。每例保存 68 个探针、9,999 个原始样本，实际范围为 0–99.99 ps。0.17→0.19 ps 处保留一段 0.02 ps 的实际存盘间隔。

| 权重及运行清单 | 输入 | SE 行源（µA） | 退出码 | 样本数 | 机械及绘图 QA |
| --- | --- | ---: | ---: | ---: | --- |
| [[15, 15, 15, 15]](../../../runs/E3_SJTL1211_W15-15-15-15_X1111_SE400_A01/manifest.json) | 1111 | 400 | 0 | 9,999 | PASS |
| [[15, 15, 15, 15]](../../../runs/E3_SJTL1211_W15-15-15-15_X1111_SE375_A01/manifest.json) | 1111 | 375 | 0 | 9,999 | PASS |
| [[13, 6, 9, 3]](../../../runs/E3_SJTL1211_W13-6-9-3_X1111_SE400_A01/manifest.json) | 1111 | 400 | 0 | 9,999 | PASS |
| [[13, 6, 9, 3]](../../../runs/E3_SJTL1211_W13-6-9-3_X1111_SE375_A01/manifest.json) | 1111 | 375 | 0 | 9,999 | PASS |
| [[13, 6, 9, 3]](../../../runs/E3_SJTL1211_W13-6-9-3_X1011_SE400_A01/manifest.json) | 1011 | 400 | 0 | 9,999 | PASS |
| [[13, 6, 9, 3]](../../../runs/E3_SJTL1211_W13-6-9-3_X1011_SE375_A01/manifest.json) | 1011 | 375 | 0 | 9,999 | PASS |
| [[0, 0, 0, 0]](../../../runs/E3_SJTL1211_W0-0-0-0_X1111_SE400_A01/manifest.json) | 1111 | 400 | 0 | 9,999 | PASS |
| [[0, 0, 0, 0]](../../../runs/E3_SJTL1211_W0-0-0-0_X1111_SE375_A01/manifest.json) | 1111 | 375 | 0 | 9,999 | PASS |

400 与 375 µA 为选中行 SE 源的给定值。每例的 `probe_manifest.csv` 给出 16 个 R_SE 支路电流的端点、方向和单位。 [原始数据 QA](analysis/raw_qa.json) · [网表对照](analysis/deck_diff_qa.json) · [可视化清单](analysis/visualization_manifest.json)

状态为 AWAITING_SCIENTIFIC_REVIEW。
