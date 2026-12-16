# M3_T100 · 方案 B

继承 M3 的 20261216_150104_Zh4uNj。W=0111/1111/0001/0011，X=1100,1010,1101,1011。权重仅装载一次。T=100 ps，SE 槽起点为 [265, 365, 465, 565] ps，B0～B3 延后 70 ps 触发，B4～B5 延后 85 ps 触发。步长 0.01 ps，终点 725 ps。

[调度表](read_schedule.csv) 按各位 CLK_RAW 触发至同位下轮触发登记 SUM 左闭右开观察窗，末轮至仿真终点。六路实际 CLK 保存在 CSV。理论值仅供参考。

[输入哈希](CASE_MANIFEST.json) · [探针](PROBE_MAP.csv)。手改 stimulus.inc 后同步更新调度表。用 `bash run.sh --html` 新运行，或用 `bash run.sh --html-only results/RUN` 只重画。

[运行 20261216_172402_IMznCH](results/20261216_172402_IMznCH/) · [实际控制波形](results/20261216_172402_IMznCH/control.html) · [六位 SUM](results/20261216_172402_IMznCH/res.html) · [输入、哈希与机械记录](evidence/20261216_172402_IMznCH/run_qa.json) · [包校验](handoff/PACKAGE_QA.json)
