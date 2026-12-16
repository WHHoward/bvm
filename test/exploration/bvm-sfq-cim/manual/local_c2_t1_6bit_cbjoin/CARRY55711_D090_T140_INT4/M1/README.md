# M1 · 55711 连续读出

继承 R1 的实际运行 20261216_112631_NazkEU。W=1111/1111/1111/1111，4 轮 X（R0→R3）为 1111,1111,1111,1111，理论部分和为 [60, 60, 60, 60]。一次装载，140 ps 间隔，D=90 ps。SE 时槽起点为 265、405、545、685 ps；六个时钟源的同步触发时刻为 355、495、635、775 ps。步长 0.01 ps，终点 840 ps，收尾 [825,840) ps。

MSB 优先，输入 [15, 15, 15, 15]，理论点积 900。仅采集各位平面的六位输出。

[逐轮输入、理论 Y 与观察窗](read_schedule.csv) · [输入来源及 SHA-256](CASE_MANIFEST.json) · [探针映射](PROBE_MAP.csv)。在本目录修改 stimulus.inc 时同步更新调度表。执行 `bash run.sh --html` 生成新结果，或用 `bash run.sh --html-only results/RUN` 只重画已有 CSV。

[运行 20261216_150042_G8ERbc](results/20261216_150042_G8ERbc/) · [实际控制波形](results/20261216_150042_G8ERbc/control.html) · [六位 SUM](results/20261216_150042_G8ERbc/res.html) · [输入、哈希与机械记录](evidence/20261216_150042_G8ERbc/run_qa.json) · [包校验](handoff/PACKAGE_QA.json)
