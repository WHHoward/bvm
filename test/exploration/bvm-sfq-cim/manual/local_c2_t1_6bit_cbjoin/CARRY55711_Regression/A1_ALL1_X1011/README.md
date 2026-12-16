# 55711 · A1_ALL1_X1011

W=1111/1111/1111/1111，X=1011（行 R0→R3，行内 C0→C3），理论 Y=45，B5→B0 为 101101。15 ps 全局清零，65/115/165/215 ps 逐行装载，265 ps 选行读槽，400 ps 六个时钟源同步触发，480 ps 结束。见 [输入身份](CASE_MANIFEST.json) 和 [探针映射](PROBE_MAP.csv)。

本目录可直接修改 deck.cir、stimulus.inc 或 sources_work/。执行 `bash run.sh --html` 创建独立运行目录并绘制六页，执行 `bash run.sh --html-only results/RUN` 只重画已有结果。

[本次结果 20261216_110820_2GRdxa](results/20261216_110820_2GRdxa/) · [汇合前 Carry](results/20261216_110820_2GRdxa/t1_merge.html) · [T1 输入](results/20261216_110820_2GRdxa/t1_in.html) · [六位 SUM](results/20261216_110820_2GRdxa/res.html) · [运行记录](evidence/20261216_110820_2GRdxa/run_qa.json) · [归档校验](handoff/PACKAGE_QA.json)
