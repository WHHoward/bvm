# ACC6_Y00_CBJOIN_CARRY55511

目标 W=0000/0000/0000/0000（R0→R3，行内 C0→C3），X=1111（R0→R3）。登记理论 Y=0，B5→B0 为 000000。沿用 55511 的完整网表和所有探针，stimulus.inc 逐字节取自 ACC6_Y00_U0_X1111 的实际输入快照。[输入来源与哈希](CASE_MANIFEST.json) · [探针映射](PROBE_MAP.csv)

进位支路 B1～B5 的 sJTL 总数依次为 5、5、5、1、1。原六份 stacked 图用同一 raw.csv。进入本目录修改 deck.cir、stimulus.inc 或 sources_work/ 后执行 `bash run.sh --html`，独立结果保存在 results/ 下。只重画已有结果用 `bash run.sh --html-only results/RUN`。

[本次结果 20261211_174009_9B7vvR](results/20261211_174009_9B7vvR/) · [六位 SUM](results/20261211_174009_9B7vvR/res.html) · [进位支路 CB 前](results/20261211_174009_9B7vvR/t1_merge.html) · [运行、输入与归档校验](evidence/20261211_174009_9B7vvR/run_qa.json)
