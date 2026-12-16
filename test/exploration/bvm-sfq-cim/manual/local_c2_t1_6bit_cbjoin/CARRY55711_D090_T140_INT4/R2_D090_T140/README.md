# R2_D090_T140 · 55711 连续读出

继承 R2 的实际运行 20261216_112631_YvVkQk。W=1111/1111/1111/1111，5 轮 X（R0→R3）为 1111,1000,0000,0111,1111，理论部分和为 [60, 15, 0, 45, 60]。一次装载，140 ps 间隔，D=90 ps。SE 时槽起点为 265、405、545、685、825 ps；六个时钟源的同步触发时刻为 355、495、635、775、915 ps。步长 0.01 ps，终点 980 ps，收尾 [965,980) ps。

沿用原五轮输入。

[逐轮输入、理论 Y 与观察窗](read_schedule.csv) · [输入来源及 SHA-256](CASE_MANIFEST.json) · [探针映射](PROBE_MAP.csv)。在本目录修改 stimulus.inc 时同步更新调度表。执行 `bash run.sh --html` 生成新结果，或用 `bash run.sh --html-only results/RUN` 只重画已有 CSV。

[运行 20261216_150017_Rtz5Ab](results/20261216_150017_Rtz5Ab/) · [实际控制波形](results/20261216_150017_Rtz5Ab/control.html) · [六位 SUM](results/20261216_150017_Rtz5Ab/res.html) · [输入、哈希与机械记录](evidence/20261216_150017_Rtz5Ab/run_qa.json) · [包校验](handoff/PACKAGE_QA.json)
