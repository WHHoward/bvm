# R1_D090_T150 · 55711 连续读出

继承 R1_D090 的实际运行 20261216_140325_PTTsO1。W=1111/1111/1111/1111，五轮 X（R0→R3）为 1111,1111,1111,1111,1111。一次装载，150 ps 间隔，D=90 ps。SE 时槽起点为 265、415、565、715、865 ps；六个时钟源的同步触发时刻为 355、505、655、805、955 ps。步长 0.01 ps，终点 1030 ps，收尾 [1015,1030) ps。

[逐轮输入、理论 Y 与观察窗](read_schedule.csv) · [输入来源及 SHA-256](CASE_MANIFEST.json) · [探针映射](PROBE_MAP.csv)。在本目录修改 stimulus.inc 时同步更新调度表。执行 `bash run.sh --html` 生成新结果，或用 `bash run.sh --html-only results/RUN` 只重画已有 CSV。

[运行 20261216_142135_AcA0I8](results/20261216_142135_AcA0I8/) · [实际控制波形](results/20261216_142135_AcA0I8/control.html) · [六位 SUM](results/20261216_142135_AcA0I8/res.html) · [输入、哈希与机械记录](evidence/20261216_142135_AcA0I8/run_qa.json) · [包校验](handoff/PACKAGE_QA.json)
