# E2 八轮连续读取执行记录

6 次 JoSIM 求解均退出 0，机械 QA 与 HTML 对照均通过。每例保存 27 个 STANDARD 信号和实际时间列，原始相位以 rad 保存。0.17→0.19 ps 处有一段 0.02 ps 的实际存盘间隔。每个 HTML 覆盖实际存盘范围，显示四路 QB 输出电流与 OUT 电压。

| 运行清单 | 权重 | 读间隔（ps） | STOP（ps） | 原始采样数 | 实际范围（ps） | 窗口记录 |
| --- | --- | ---: | ---: | ---: | --- | --- |
| [SJTL1211_W1111_R60_N8_Sff7567aa1ceb_A01](../../../runs/SJTL1211_W1111_R60_N8_Sff7567aa1ceb_A01/manifest.json) | 1111 | 60 | 530 | 52,999 | 0–529.99 | [逐轮窗口](../../../runs/SJTL1211_W1111_R60_N8_Sff7567aa1ceb_A01/read_windows.json) |
| [SJTL1211_W1111_R50_N8_Sff7567aa1ceb_A01](../../../runs/SJTL1211_W1111_R50_N8_Sff7567aa1ceb_A01/manifest.json) | 1111 | 50 | 450 | 44,999 | 0–449.99 | [逐轮窗口](../../../runs/SJTL1211_W1111_R50_N8_Sff7567aa1ceb_A01/read_windows.json) |
| [SJTL1211_W1010_R60_N8_Sff7567aa1ceb_A01](../../../runs/SJTL1211_W1010_R60_N8_Sff7567aa1ceb_A01/manifest.json) | 1010 | 60 | 530 | 52,999 | 0–529.99 | [逐轮窗口](../../../runs/SJTL1211_W1010_R60_N8_Sff7567aa1ceb_A01/read_windows.json) |
| [SJTL1211_W1010_R50_N8_Sff7567aa1ceb_A01](../../../runs/SJTL1211_W1010_R50_N8_Sff7567aa1ceb_A01/manifest.json) | 1010 | 50 | 450 | 44,999 | 0–449.99 | [逐轮窗口](../../../runs/SJTL1211_W1010_R50_N8_Sff7567aa1ceb_A01/read_windows.json) |
| [SJTL1211_W0101_R60_N8_Sff7567aa1ceb_A01](../../../runs/SJTL1211_W0101_R60_N8_Sff7567aa1ceb_A01/manifest.json) | 0101 | 60 | 530 | 52,999 | 0–529.99 | [逐轮窗口](../../../runs/SJTL1211_W0101_R60_N8_Sff7567aa1ceb_A01/read_windows.json) |
| [SJTL1211_W0101_R50_N8_Sff7567aa1ceb_A01](../../../runs/SJTL1211_W0101_R50_N8_Sff7567aa1ceb_A01/manifest.json) | 0101 | 50 | 450 | 44,999 | 0–449.99 | [逐轮窗口](../../../runs/SJTL1211_W0101_R50_N8_Sff7567aa1ceb_A01/read_windows.json) |

逐轮窗口采用 [起点, 终点)；0000 有窗口且选中单元为空。60 ps 组每轮保存 6,000 个样本，50 ps 组每轮保存 5,000 个样本。 [各窗口的实际存盘核对](analysis/raw_qa.json) · [可视化清单](analysis/visualization_manifest.json)

状态为 AWAITING_SCIENTIFIC_REVIEW。
