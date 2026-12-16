# R4_D085_T100

继承 R4_D090_T100 的 20261216_164841_v0TZnj，W=0111/1111/0001/0011，五轮 X 为 1111,1000,0000,0111,1111。一次写入，T=100 ps，D=85 ps。SE 槽起点为 265、365、465、565、665 ps。六路 CLK_RAW 在 350、450、550、650、750 ps 同时触发。步长 0.01 ps，终点 825 ps。

[调度表](read_schedule.csv) 分列数据窗和 SUM 窗。SUM 从本轮 CLK_RAW 到下一轮 CLK_RAW，末轮到 825 ps。均左闭右开。理论值仅作登记。

[输入快照哈希](CASE_MANIFEST.json) · [探针](PROBE_MAP.csv)。手改 stimulus.inc 后同步调整调度表。用 `bash run.sh --html` 新运行，或用 `bash run.sh --html-only results/RUN` 只重画。

[运行 20261216_170535_p5yLXn](results/20261216_170535_p5yLXn/) · [实际控制波形](results/20261216_170535_p5yLXn/control.html) · [六位 SUM](results/20261216_170535_p5yLXn/res.html) · [输入、哈希与机械记录](evidence/20261216_170535_p5yLXn/run_qa.json) · [包校验](handoff/PACKAGE_QA.json)
