# R4 · 55711 连续计算

W=0111/1111/0001/0011（R0→R3，行内 C0→C3）。沿用 A2_W06_Y49 的 15 ps 清零和 65、115、165、215 ps 逐行装载，226 ps 后 WL/BL 源为零。五轮输入按 R0→R3 为 1111, 1000, 0000, 0111, 1111，理论 Y 依次为 49, 14, 0, 35, 49。

[五轮排程](read_schedule.csv) · [输入快照哈希与继承来源](CASE_MANIFEST.json) · [探针映射](PROBE_MAP.csv)。每轮从 SE 时槽起点起取 200 ps 左闭右开观察窗，另留 [1265,1280) ps 收尾。0000 表示 SE 静默，六个 T1 仍收到各自的时钟触发。时刻以源为准，实际 CLK 见 CSV。

在本目录直接编辑 stimulus.inc、deck.cir 或 sources_work/，执行 `bash run.sh --html` 产生独立结果。只重画用 `bash run.sh --html-only results/RUN`。调度表记录本次登记条件，手改激励时同步更新相应记录。

本次 [结果 20261216_112659_ioYbHy](results/20261216_112659_ioYbHy/) · [控制信号](results/20261216_112659_ioYbHy/control.html) · [六位 SUM](results/20261216_112659_ioYbHy/res.html) · [运行 QA](evidence/20261216_112659_ioYbHy/run_qa.json) · [ZIP 校验](handoff/PACKAGE_QA.json)
