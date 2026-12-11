# ACC6_Y15_ALL1_X1000 · CB 公共节点

目标 W=1111/1111/1111/1111（每行按 C0→C3），X=1000（R0→R3），理论 Y=15。本组激励逐字节复用[上一轮同条件](../../local_c2_t1_6bit/ACC6_Y15_ALL1_X1000/stimulus.inc)。

从仓库根目录运行：
```bash
cd test/exploration/bvm-sfq-cim/manual/local_c2_t1_6bit_cbjoin/ACC6_Y15_ALL1_X1000
bash run.sh --html
```
编辑本目录的 deck.cir、stimulus.inc 或 sources_work/ 后执行即可；results/ 为每次执行保留独立输入、raw 与日志。只重画已有 CSV 用 `bash run.sh --html-only results/RUN`。图页及接线见[批次说明](../README.md)。

本次 [raw.csv 和六份 HTML](results/20261211_164626_O58kyZ/) · [六位 SUM](results/20261211_164626_O58kyZ/res.html) · [运行和哈希记录](evidence/20261211_164626_O58kyZ/run_qa.json)
