# M2_T100 · 325 JJ

继承 [电路与时钟](../../CARRY55711_SUM_1JTL2/M3_T100/README.md)。W=0001/0011/0111/1111，X=1100,1010,0000,1101，整数模型理论值为 [20, 22, 0, 35]。写入一次，T=100 ps，B0～B3 延后 70 ps，B4～B5 延后 85 ps，终点 725 ps。

[逐位时窗](read_schedule.csv) · [输入哈希](CASE_MANIFEST.json) · [探针](PROBE_MAP.csv)。手改 stimulus.inc 时同步更新调度表。用 `bash run.sh --html` 新运行，或 `bash run.sh --html-only results/RUN` 只重画。

[运行 20261216_190630_pzyaTX](results/20261216_190630_pzyaTX/) · [实际控制波形](results/20261216_190630_pzyaTX/control.html) · [六位 SUM](results/20261216_190630_pzyaTX/res.html) · [输入、哈希与机械记录](evidence/20261216_190630_pzyaTX/run_qa.json) · [包校验](handoff/PACKAGE_QA.json)
