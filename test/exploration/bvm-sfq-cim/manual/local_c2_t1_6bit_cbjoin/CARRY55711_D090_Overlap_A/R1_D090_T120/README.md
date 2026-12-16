# R1_D090_T120 · 55711 连续读出

继承 R1_D090 的实际运行 20261216_140325_PTTsO1。W=1111/1111/1111/1111，五轮 X（R0→R3）为 1111,1111,1111,1111,1111。一次装载，120 ps 间隔，D=90 ps。SE 时槽起点为 265、385、505、625、745 ps；六个时钟源的同步触发时刻为 355、475、595、715、835 ps。步长 0.01 ps，终点 905 ps，收尾 [865,905) ps。

数据窗从 SE 槽起点开始，长度为 T。SUM 窗从本轮 CLK_RAW 至下轮 CLK_RAW，末轮至仿真终点。均左闭右开，实际 CLK_B0～B5 另有波形。

[逐轮输入、理论 Y 与观察窗](read_schedule.csv) · [输入来源及 SHA-256](CASE_MANIFEST.json) · [探针映射](PROBE_MAP.csv)。在本目录修改 stimulus.inc 时同步更新调度表。执行 `bash run.sh --html` 生成新结果，或用 `bash run.sh --html-only results/RUN` 只重画已有 CSV。

[运行 20261216_164806_f5NSz1](results/20261216_164806_f5NSz1/) · [实际控制波形](results/20261216_164806_f5NSz1/control.html) · [六位 SUM](results/20261216_164806_f5NSz1/res.html) · [输入、哈希与机械记录](evidence/20261216_164806_f5NSz1/run_qa.json) · [包校验](handoff/PACKAGE_QA.json)
