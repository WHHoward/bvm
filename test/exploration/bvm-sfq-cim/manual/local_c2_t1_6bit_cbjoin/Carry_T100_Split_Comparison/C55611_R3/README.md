# C55611_R3 · 分级时钟 Carry 对照

B1～B5 的 sJTL 总数依次为 ['5', '5', '6', '1', '1']。继承 R3_D090_T140 的 20261216_150017_aQkvi2。W=0001/0011/0111/1111，X=1111,1000,0000,0111,1111。权重仅装载一次。T=100 ps，SE 槽起点为 [265, 365, 465, 565, 665] ps，B0～B3 延后 70 ps 触发，B4～B5 延后 85 ps 触发。步长 0.01 ps，终点 825 ps。

[调度表](read_schedule.csv) 按各位 CLK_RAW 触发至同位下轮触发登记 SUM 左闭右开观察窗，末轮至仿真终点。六路实际 CLK 保存在 CSV。理论值仅供参考。

[输入哈希](CASE_MANIFEST.json) · [探针](PROBE_MAP.csv)。手改 stimulus.inc 后同步更新调度表。用 `bash run.sh --html` 新运行，或用 `bash run.sh --html-only results/RUN` 只重画。

[运行 20261216_175120_70GICC](results/20261216_175120_70GICC/) · [实际控制波形](results/20261216_175120_70GICC/control.html) · [六位 SUM](results/20261216_175120_70GICC/res.html) · [输入、哈希与机械记录](evidence/20261216_175120_70GICC/run_qa.json) · [包校验](handoff/PACKAGE_QA.json)
