# E3.04.03 联合参数批次执行记录

12 个 A01 均退出 0，机械 QA 与两份本地 HTML 核对均通过。每例保存 74 路探针、9,999 个原始样本，实际存盘范围为 0–99.99 ps。原网格在 0.17→0.19 ps 处有一个 0.02 ps 间隔。共享 SE 源的存盘 trace 已按实际时间点与冻结 PWL 逐点核对。

| 工况清单 | 候选 | 权重 | 退出码 | 样本数 | 机械与可视化 QA |
| --- | --- | --- | ---: | ---: | --- |
| [E3_SHARED1X4_5JJ_C1_P2_W0000_A01](../../../../runs/E3_SHARED1X4_5JJ_C1_P2_W0000_A01/manifest.json) | C1 | 0000 | 0 | 9,999 | PASS |
| [E3_SHARED1X4_5JJ_C1_P2_W1000_A01](../../../../runs/E3_SHARED1X4_5JJ_C1_P2_W1000_A01/manifest.json) | C1 | 1000 | 0 | 9,999 | PASS |
| [E3_SHARED1X4_5JJ_C1_P2_W1110_A01](../../../../runs/E3_SHARED1X4_5JJ_C1_P2_W1110_A01/manifest.json) | C1 | 1110 | 0 | 9,999 | PASS |
| [E3_SHARED1X4_5JJ_C1_P2_W1111_A01](../../../../runs/E3_SHARED1X4_5JJ_C1_P2_W1111_A01/manifest.json) | C1 | 1111 | 0 | 9,999 | PASS |
| [E3_SHARED1X4_5JJ_C2_P2_W0000_A01](../../../../runs/E3_SHARED1X4_5JJ_C2_P2_W0000_A01/manifest.json) | C2 | 0000 | 0 | 9,999 | PASS |
| [E3_SHARED1X4_5JJ_C2_P2_W1000_A01](../../../../runs/E3_SHARED1X4_5JJ_C2_P2_W1000_A01/manifest.json) | C2 | 1000 | 0 | 9,999 | PASS |
| [E3_SHARED1X4_5JJ_C2_P2_W1110_A01](../../../../runs/E3_SHARED1X4_5JJ_C2_P2_W1110_A01/manifest.json) | C2 | 1110 | 0 | 9,999 | PASS |
| [E3_SHARED1X4_5JJ_C2_P2_W1111_A01](../../../../runs/E3_SHARED1X4_5JJ_C2_P2_W1111_A01/manifest.json) | C2 | 1111 | 0 | 9,999 | PASS |
| [E3_SHARED1X4_5JJ_C3_P2_W0000_A01](../../../../runs/E3_SHARED1X4_5JJ_C3_P2_W0000_A01/manifest.json) | C3 | 0000 | 0 | 9,999 | PASS |
| [E3_SHARED1X4_5JJ_C3_P2_W1000_A01](../../../../runs/E3_SHARED1X4_5JJ_C3_P2_W1000_A01/manifest.json) | C3 | 1000 | 0 | 9,999 | PASS |
| [E3_SHARED1X4_5JJ_C3_P2_W1110_A01](../../../../runs/E3_SHARED1X4_5JJ_C3_P2_W1110_A01/manifest.json) | C3 | 1110 | 0 | 9,999 | PASS |
| [E3_SHARED1X4_5JJ_C3_P2_W1111_A01](../../../../runs/E3_SHARED1X4_5JJ_C3_P2_W1111_A01/manifest.json) | C3 | 1111 | 0 | 9,999 | PASS |

[候选参数、源哈希与实际 PWL](experiment.yaml) · [机械 QA](analysis/raw_qa.json) · [冻结输入比对](analysis/deck_diff_qa.json) · [两份本地图清单](analysis/visualization_manifest.json)

状态为 AWAITING_SCIENTIFIC_REVIEW。
