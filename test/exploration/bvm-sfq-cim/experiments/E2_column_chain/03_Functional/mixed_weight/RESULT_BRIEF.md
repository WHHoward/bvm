# E2 混合权重执行记录

16 次 JoSIM 求解均退出 0，机械与 HTML QA 均通过。每例保存 27 个信号及实际时间列，共 9,999 行数据，实际存盘范围为 0–99.99 ps。原始存盘网格在 0.17→0.19 ps 处有一段 0.02 ps 间隔。每例的本地 HTML 显示四路 QB 输出电流与 OUT 电压。

| 工况 | 权重 | 输入 | 退出码 | 样本数 | 机械与绘图 QA |
| --- | --- | --- | ---: | ---: | --- |
| [SJTL1211_W0000_X1111_A01](../../../../runs/SJTL1211_W0000_X1111_A01/manifest.json) | 0000 | 1111 | 0 | 9,999 | PASS |
| [SJTL1211_W1000_X1111_A01](../../../../runs/SJTL1211_W1000_X1111_A01/manifest.json) | 1000 | 1111 | 0 | 9,999 | PASS |
| [SJTL1211_W0100_X1111_A01](../../../../runs/SJTL1211_W0100_X1111_A01/manifest.json) | 0100 | 1111 | 0 | 9,999 | PASS |
| [SJTL1211_W0010_X1111_A01](../../../../runs/SJTL1211_W0010_X1111_A01/manifest.json) | 0010 | 1111 | 0 | 9,999 | PASS |
| [SJTL1211_W0001_X1111_A01](../../../../runs/SJTL1211_W0001_X1111_A01/manifest.json) | 0001 | 1111 | 0 | 9,999 | PASS |
| [SJTL1211_W1100_X1111_A01](../../../../runs/SJTL1211_W1100_X1111_A01/manifest.json) | 1100 | 1111 | 0 | 9,999 | PASS |
| [SJTL1211_W0011_X1111_A01](../../../../runs/SJTL1211_W0011_X1111_A01/manifest.json) | 0011 | 1111 | 0 | 9,999 | PASS |
| [SJTL1211_W1010_X1111_A01](../../../../runs/SJTL1211_W1010_X1111_A01/manifest.json) | 1010 | 1111 | 0 | 9,999 | PASS |
| [SJTL1211_W0101_X1111_A01](../../../../runs/SJTL1211_W0101_X1111_A01/manifest.json) | 0101 | 1111 | 0 | 9,999 | PASS |
| [SJTL1211_W1110_X1111_A01](../../../../runs/SJTL1211_W1110_X1111_A01/manifest.json) | 1110 | 1111 | 0 | 9,999 | PASS |
| [SJTL1211_W0111_X1111_A01](../../../../runs/SJTL1211_W0111_X1111_A01/manifest.json) | 0111 | 1111 | 0 | 9,999 | PASS |
| [SJTL1211_W1010_X0101_A01](../../../../runs/SJTL1211_W1010_X0101_A01/manifest.json) | 1010 | 0101 | 0 | 9,999 | PASS |
| [SJTL1211_W0101_X1010_A01](../../../../runs/SJTL1211_W0101_X1010_A01/manifest.json) | 0101 | 1010 | 0 | 9,999 | PASS |
| [SJTL1211_W1010_X1010_A01](../../../../runs/SJTL1211_W1010_X1010_A01/manifest.json) | 1010 | 1010 | 0 | 9,999 | PASS |
| [SJTL1211_W0101_X0101_A01](../../../../runs/SJTL1211_W0101_X0101_A01/manifest.json) | 0101 | 0101 | 0 | 9,999 | PASS |
| [SJTL1211_W1010_X1100_A01](../../../../runs/SJTL1211_W1010_X1100_A01/manifest.json) | 1010 | 1100 | 0 | 9,999 | PASS |

仓库中每例的 manifest 记录探针、原始数据及 HTML 的哈希。归档内各例路径为 `runs/<运行 ID>/raw.csv`、`probe_manifest.csv`、`manifest.json`。

[实验定义](experiment.yaml) · [机械 QA](analysis/raw_qa.json) · [可视化清单](analysis/visualization_manifest.json)

执行状态为 AWAITING_SCIENTIFIC_REVIEW。
