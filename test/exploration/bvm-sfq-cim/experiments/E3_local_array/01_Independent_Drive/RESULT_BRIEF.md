# E3.1 4×4 独立驱动执行记录

5 次 JoSIM 求解均退出 0，机械 QA 与四列 OUT 的 HTML 核对均通过。每例保留 52 个探针和原始时间。0.17→0.19 ps 处保留一段 0.02 ps 的实际存盘间隔。

| 运行清单 | 四行十进制权重 | 输入 | STOP（ps） | 原始采样数 | 实际范围（ps） |
| --- | --- | --- | ---: | ---: | --- |
| [E3-01](../../../runs/E3_SJTL1211_W15-15-15-15_X1111_A01/manifest.json) | [15, 15, 15, 15] | 1111 | 100 | 9,999 | 0–99.99 |
| [E3-02](../../../runs/E3_SJTL1211_W0-0-0-0_X1111_A01/manifest.json) | [0, 0, 0, 0] | 1111 | 100 | 9,999 | 0–99.99 |
| [E3-03](../../../runs/E3_SJTL1211_W13-6-9-3_X1011_A01/manifest.json) | [13, 6, 9, 3] | 1011 | 100 | 9,999 | 0–99.99 |
| [E3-04](../../../runs/E3_SJTL1211_W1-2-4-8_X1111_A01/manifest.json) | [1, 2, 4, 8] | 1111 | 100 | 9,999 | 0–99.99 |
| [E3-05](../../../runs/E3_SJTL1211_W13-6-9-3_R50_N8_Sff7567aa1ceb_A01/manifest.json) | [13, 6, 9, 3] | [八轮](../../../runs/E3_SJTL1211_W13-6-9-3_R50_N8_Sff7567aa1ceb_A01/read_windows.json) | 450 | 44,999 | 0–449.99 |

C0→C3 对应位权 1、2、4、8。E3-05 八轮窗口各保存 5,000 个样本。 [逐窗口实际存盘核对](analysis/raw_qa.json) · [拓扑 QA](analysis/deck_diff_qa.json) · [可视化清单](analysis/visualization_manifest.json)

状态为 AWAITING_SCIENTIFIC_REVIEW。
