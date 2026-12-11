# ACC6_Y60_ALL1_X1111

目标 W=1111/1111/1111/1111（各行 C0→C3），X=1111（R0→R3）。登记理论 Y=60，按 B5→B0 的六位串为 111100。见[进位接线和时序](../README.md)。

从仓库根目录运行：
```bash
cd test/exploration/bvm-sfq-cim/manual/local_c2_t1_6bit/ACC6_Y60_ALL1_X1111
bash run.sh --html
```
修改实际 deck.cir、stimulus.inc 或 sources_work/ 后重新运行会创建独立 results/ 子目录。只重画用 `bash run.sh --html-only results/RUN`。

[本次运行 20261211_160858_EII37D](results/20261211_160858_EII37D/) · [缓冲 SUM 与最高位 Carry](results/20261211_160858_EII37D/res.html) · [输入哈希、探针及机械 QA](evidence/20261211_160858_EII37D/run_qa.json)
