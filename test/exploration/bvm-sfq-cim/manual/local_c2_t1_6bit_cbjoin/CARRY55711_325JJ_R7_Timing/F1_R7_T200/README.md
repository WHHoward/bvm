# F1_R7_T200 · 325 JJ 时序对照

继承 R7_T100 的 20261216_190703_Yxqtlg。W=1011/1110/1101/0111，X=1111,0111,1001,0000,1111。权重仅装载一次。T=200 ps，SE 槽起点为 [265, 465, 665, 865, 1065] ps，B0～B5 各位 CLK_RAW 延迟依次为 [135, 135, 135, 135, 135, 135] ps。步长 0.01 ps，终点 1280 ps。

[调度表](read_schedule.csv) 按各位 CLK_RAW 触发至同位下轮触发登记 SUM 左闭右开观察窗，末轮至仿真终点。六路实际 CLK 保存在 CSV。理论值仅供参考。

[输入哈希](CASE_MANIFEST.json) · [探针](PROBE_MAP.csv)。手改 stimulus.inc 后同步更新调度表。用 `bash run.sh --html` 新运行，或用 `bash run.sh --html-only results/RUN` 只重画。

[运行 20261216_192208_LEbZvk](results/20261216_192208_LEbZvk/) · [实际控制波形](results/20261216_192208_LEbZvk/control.html) · [六位 SUM](results/20261216_192208_LEbZvk/res.html) · [输入、哈希与机械记录](evidence/20261216_192208_LEbZvk/run_qa.json) · [包校验](handoff/PACKAGE_QA.json)
