# ACC6_Y15_ALL1_X1000

目标 W=1111/1111/1111/1111（各行 C0→C3），X=1000（R0→R3）。登记理论 Y=15，按 B5→B0 的六位串为 001111。见[进位接线和时序](../README.md)。

从仓库根目录运行：
```bash
cd test/exploration/bvm-sfq-cim/manual/local_c2_t1_6bit/ACC6_Y15_ALL1_X1000
bash run.sh --html
```
修改实际 deck.cir、stimulus.inc 或 sources_work/ 后重新运行会创建独立 results/ 子目录。只重画用 `bash run.sh --html-only results/RUN`。

[本次运行 20261211_160758_awcCVj](results/20261211_160758_awcCVj/) · [缓冲 SUM 与最高位 Carry](results/20261211_160758_awcCVj/res.html) · [输入哈希、探针及机械 QA](evidence/20261211_160758_awcCVj/run_qa.json)
