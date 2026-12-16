# R3_T110 · 325 JJ 时序对照

继承 R3_T100 的 20261216_180706_Fh4GR8。W=0001/0011/0111/1111，X=1111,1000,0000,0111,1111，理论值为 [49, 8, 0, 41, 49]。权重仅装载一次。T=110 ps，SE 槽起点为 [265, 375, 485, 595, 705] ps，B0～B5 各位 CLK_RAW 延迟依次为 [70, 70, 70, 85, 100, 110] ps。步长 0.01 ps，终点 885 ps。

[调度表](read_schedule.csv) 按各位 CLK_RAW 触发至同位下轮触发登记 SUM 左闭右开观察窗，末轮至仿真终点。六路实际 CLK 保存在 CSV。理论值仅供参考。

[输入哈希](CASE_MANIFEST.json) · [探针](PROBE_MAP.csv)。手改 stimulus.inc 后同步更新调度表。用 `bash run.sh --html` 新运行，或用 `bash run.sh --html-only results/RUN` 只重画。

[运行 20261216_192909_a1B2pp](results/20261216_192909_a1B2pp/) · [实际控制波形](results/20261216_192909_a1B2pp/control.html) · [六位 SUM](results/20261216_192909_a1B2pp/res.html) · [输入、哈希与机械记录](evidence/20261216_192909_a1B2pp/run_qa.json) · [包校验](handoff/PACKAGE_QA.json)
