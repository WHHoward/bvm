# R3_T100 · 每位 SUM 一只 jtl2

继承 [C55711_R3](../../Carry_T100_Split_Comparison/C55711_R3/README.md) 的运行 20261216_175105_Ktisjj。仅保留每位 SUM 的第一只 jtl2，直连 SUM_OUT 和原 12 Ω 负载。OVF 与时钟链不变。W=0001/0011/0111/1111，X=1111,1000,0000,0111,1111。T=100 ps，B0～B3 延后 70 ps、B4～B5 延后 85 ps，终点 825 ps。

[逐位 SUM 窗及理论值](read_schedule.csv) · [输入哈希及 JJ 清单](CASE_MANIFEST.json) · [探针](PROBE_MAP.csv)。可直接修改 deck.cir、stimulus.inc 和 sources_work。用 `bash run.sh --html` 新运行，或 `bash run.sh --html-only results/RUN` 只重画。

[运行 20261216_180706_Fh4GR8](results/20261216_180706_Fh4GR8/) · [实际控制波形](results/20261216_180706_Fh4GR8/control.html) · [六位 SUM](results/20261216_180706_Fh4GR8/res.html) · [输入、哈希与机械记录](evidence/20261216_180706_Fh4GR8/run_qa.json) · [包校验](handoff/PACKAGE_QA.json)
