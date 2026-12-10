# 四组执行记录

每组 JoSIM 退出码 0，模型警告 0 条。每份 raw.csv 有 88 路信号和时间列。各组首次写入前的观察窗保留实际值。下表的末窗为 R3 的完整登记读窗。

|运行 ID|raw 字节|样本数|最后样本 ps|末读窗样本数|逐事件数值|
|---|---:|---:|---:|---:|---|
|C2_SW4X4_U0_A01|62,672,278|51,499|514.99|10000|[窗口数值](../../../runs/C2_SW4X4_U0_A01/window_stats.csv) · [机械 QA](../../../runs/C2_SW4X4_U0_A01/manifest.json)|
|C2_SW4X4_U1_A01|60,194,187|51,499|514.99|10000|[窗口数值](../../../runs/C2_SW4X4_U1_A01/window_stats.csv) · [机械 QA](../../../runs/C2_SW4X4_U1_A01/manifest.json)|
|C2_SW4X4_S_PLUS_A01|183,444,335|151,499|1514.99|10000|[窗口数值](../../../runs/C2_SW4X4_S_PLUS_A01/window_stats.csv) · [机械 QA](../../../runs/C2_SW4X4_S_PLUS_A01/manifest.json)|
|C2_SW4X4_S_MINUS_A01|177,989,338|151,499|1514.99|10000|[窗口数值](../../../runs/C2_SW4X4_S_MINUS_A01/window_stats.csv) · [机械 QA](../../../runs/C2_SW4X4_S_MINUS_A01/manifest.json)|

四份原始时间轴均在 0.17→0.19 ps 处跨过一个标称采样点，符合当前 JoSIM 存盘序列。所有窗口按实际时间切片，末样本不外推。独立数值复核见 check_metrics.py。已知 JS1/JS2 在不同权重行的两次或三次滑移差异沿用既有人工记录，留待后续决定。全阵列功能与半选保持由用户和阿序判读。
