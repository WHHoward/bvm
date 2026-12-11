# A1_ALL1_X0101

Part A1：W=1111/1111/1111/1111（行内 C0→C3），X=0101（R0→R3）。登记理论 Y=30，B5→B0 为 011110。65/115/165/215 ps 各行 WL 单独发写脉冲，对应目标 1 的 BL 同步发脉冲；空行只激活 WL。265 ps 读；六个时钟源在 400 ps 同步触发，480 ps 结束。输入依据及哈希见 [CASE_MANIFEST.json](CASE_MANIFEST.json)。

在本目录编辑 deck.cir、stimulus.inc 或 sources_work/ 后执行 `bash run.sh --html`。结果保存在独立 results/ 子目录。只重画用 `bash run.sh --html-only results/RUN`。
