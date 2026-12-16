# R5_T110 · 325 JJ 时序对照

继承 R5_T100 的 20261216_190644_lDokjR。W=1010/0101/1010/0101，X=1111,1010,0101,1100,1111，理论值为 [30, 10, 20, 15, 30]。权重仅装载一次。T=110 ps，SE 槽起点为 [265, 375, 485, 595, 705] ps，B0～B5 各位 CLK_RAW 延迟依次为 [70, 70, 70, 85, 100, 110] ps。步长 0.01 ps，终点 885 ps。

[调度表](read_schedule.csv) 按各位 CLK_RAW 触发至同位下轮触发登记 SUM 左闭右开观察窗，末轮至仿真终点。六路实际 CLK 保存在 CSV。理论值仅供参考。

[输入哈希](CASE_MANIFEST.json) · [探针](PROBE_MAP.csv)。手改 stimulus.inc 后同步更新调度表。用 `bash run.sh --html` 新运行，或用 `bash run.sh --html-only results/RUN` 只重画。

[运行 20261216_195606_vu7Jyk](results/20261216_195606_vu7Jyk/) · [实际控制波形](results/20261216_195606_vu7Jyk/control.html) · [六位 SUM](results/20261216_195606_vu7Jyk/res.html) · [输入、哈希与机械记录](evidence/20261216_195606_vu7Jyk/run_qa.json) · [包校验](handoff/PACKAGE_QA.json)
