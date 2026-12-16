# R4_D100 · 55711 连续读出

继承 R4 的实际运行 20261216_112659_ioYbHy。W=0111/1111/0001/0011，五轮 X（R0→R3）为 1111,1000,0000,0111,1111。一次装载，200 ps 间隔，D=100 ps。SE 时槽起点为 265、465、665、865、1065 ps；六个时钟源的同步触发时刻为 365、565、765、965、1165 ps。步长 0.01 ps，终点 1280 ps。

[逐轮输入、理论 Y 与观察窗](read_schedule.csv) · [输入来源及 SHA-256](CASE_MANIFEST.json) · [探针映射](PROBE_MAP.csv)。在本目录修改 stimulus.inc 时同步更新调度表。执行 `bash run.sh --html` 生成新结果，或用 `bash run.sh --html-only results/RUN` 只重画已有 CSV。

[运行 20261216_140355_Ogumny](results/20261216_140355_Ogumny/) · [实际控制波形](results/20261216_140355_Ogumny/control.html) · [六位 SUM](results/20261216_140355_Ogumny/res.html) · [输入、哈希与机械记录](evidence/20261216_140355_Ogumny/run_qa.json) · [包校验](handoff/PACKAGE_QA.json)
