# C2 2×4 共享写线执行记录

8 个 A01 均退出 0，网表、原始数据、窗口描述量和三组 HTML 的机械 QA 均通过。读取时保留另一行的全部输出；下表链接全部按运行组织。

| 工况 | 存盘样本数 | 实际范围（ps） | 冻结预期与时间窗 | 实际八格描述量 | 波形清单与哈希 |
| --- | ---: | --- | --- | --- | --- |
| S00 | 41,499 | 0–414.99 | [事件表](../../../runs/C2_SW2X4_S00_A01/event_schedule.json) | [L_M2 统计](../../../runs/C2_SW2X4_S00_A01/window_stats.csv) | [运行记录](../../../runs/C2_SW2X4_S00_A01/manifest.json) |
| S11 | 41,499 | 0–414.99 | [事件表](../../../runs/C2_SW2X4_S11_A01/event_schedule.json) | [L_M2 统计](../../../runs/C2_SW2X4_S11_A01/window_stats.csv) | [运行记录](../../../runs/C2_SW2X4_S11_A01/manifest.json) |
| W01 | 41,499 | 0–414.99 | [事件表](../../../runs/C2_SW2X4_W01_A01/event_schedule.json) | [L_M2 统计](../../../runs/C2_SW2X4_W01_A01/window_stats.csv) | [运行记录](../../../runs/C2_SW2X4_W01_A01/manifest.json) |
| W10 | 41,499 | 0–414.99 | [事件表](../../../runs/C2_SW2X4_W10_A01/event_schedule.json) | [L_M2 统计](../../../runs/C2_SW2X4_W10_A01/window_stats.csv) | [运行记录](../../../runs/C2_SW2X4_W10_A01/manifest.json) |
| W00 | 41,499 | 0–414.99 | [事件表](../../../runs/C2_SW2X4_W00_A01/event_schedule.json) | [L_M2 统计](../../../runs/C2_SW2X4_W00_A01/window_stats.csv) | [运行记录](../../../runs/C2_SW2X4_W00_A01/manifest.json) |
| W11 | 41,499 | 0–414.99 | [事件表](../../../runs/C2_SW2X4_W11_A01/event_schedule.json) | [L_M2 统计](../../../runs/C2_SW2X4_W11_A01/window_stats.csv) | [运行记录](../../../runs/C2_SW2X4_W11_A01/manifest.json) |
| P_PLUS | 101,498 | 0–1014.98 | [事件表](../../../runs/C2_SW2X4_P_PLUS_A01/event_schedule.json) | [L_M2 统计](../../../runs/C2_SW2X4_P_PLUS_A01/window_stats.csv) | [运行记录](../../../runs/C2_SW2X4_P_PLUS_A01/manifest.json) |
| P_MINUS | 101,498 | 0–1014.98 | [事件表](../../../runs/C2_SW2X4_P_MINUS_A01/event_schedule.json) | [L_M2 统计](../../../runs/C2_SW2X4_P_MINUS_A01/window_stats.csv) | [运行记录](../../../runs/C2_SW2X4_P_MINUS_A01/manifest.json) |

[按事件查目标、半选、未选及期望位图](EVENT_INDEX.csv) · [每条总线的绝对 KCL 残差](analysis/description_qa.json) · [各运行的不等距采样记录](analysis/raw_qa.json)

每个运行的本地目录为平台目录下的 runs/C2_SW2X4_工况_A01。res_storage.html 显示八格 L_M1/M2/M3 和两颗存储结的相位；res_buses.html 显示八条总线的总电流、总线电压和 24 条器件支路电流；res.html 显示八路 OUT、QB L3 输出电流及各 QB 的 BJ2 电压／相位。原始数据包括各 QB 全部三颗结的 V/P。读回按各自左闭右开读窗审阅相位变化。

1. 初始化参照启动窗与初始化后窗，用已登记的独立写 0/1 参考追溯方向。
2. 地址写按事件表选取目标与其余七格，对照每格前后窗的 L_M2 原始列与描述量。
3. R0、R1 读回分别查看全部八路 OUT 及对应 QB 证据。
4. 两次读回后分别查看八格存储电流与相位。实际逻辑状态待用户与阿序审阅。

scientific interpretation = NOT PERFORMED
unauthorized follow-up = none
status = AWAITING_SCIENTIFIC_REVIEW
