# A1_ALL1_X0010

Part A1：W=1111/1111/1111/1111（行内 C0→C3），X=0010（R0→R3）。登记理论 Y=15，B5→B0 为 001111。65/115/165/215 ps 各行 WL 单独发写脉冲，对应目标 1 的 BL 同步发脉冲；空行只激活 WL。265 ps 读；六个时钟源在 400 ps 同步触发，480 ps 结束。输入依据及哈希见 [CASE_MANIFEST.json](CASE_MANIFEST.json)。

在本目录编辑 deck.cir、stimulus.inc 或 sources_work/ 后执行 `bash run.sh --html`。结果保存在独立 results/ 子目录。只重画用 `bash run.sh --html-only results/RUN`。

[本次结果 20261211_175447_VWVyOl](results/20261211_175447_VWVyOl/) · [T1 总输入](results/20261211_175447_VWVyOl/t1_in.html) · [六位 SUM](results/20261211_175447_VWVyOl/res.html) · [输入、探针及机械 QA](evidence/20261211_175447_VWVyOl/run_qa.json)
