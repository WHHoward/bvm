# MC_CHECKER_X1111_J1211

目标 W（R0→R3，每行 C0→C3）为 1010/0101/1010/0101，输入 X=1111（R0→R3）。每列使用 J1211，末端各接 2 Ω。登记预期 C0→C3 为 (2, 2, 2, 2)。

15 ps 全阵列清零后逐格写入，WL/BL 每条激活总线 ±400 µA、1/9/1 ps。逐格写入顺序：65 ps R0C0, 115 ps R0C2, 165 ps R1C1, 215 ps R1C3, 265 ps R2C0, 315 ps R2C2, 365 ps R3C1, 415 ps R3C3。465 ps 各选中行同步读取，SE 每行 480 µA、1/5/1 ps。步长 0.01 ps，终点 550 ps。

从仓库根目录进入本 case。修改 stimulus.inc 的 PWL、deck.cir 的连接与探针或 sources_work/ 的参数后运行：
```bash
cd test/exploration/bvm-sfq-cim/manual/local_c2/MC_CHECKER_X1111_J1211
bash run.sh --html
```
每次输入副本、原始 CSV 和十份 HTML 保存在独立的 results/ 子目录。只重画时执行 `bash run.sh --html-only results/<run_id>`。

本次 [运行目录](results/20261211_122227_jliUAI/) · [QB 输入与输出](results/20261211_122227_jliUAI/qb_input_output.html) · [C1 来源](results/20261211_122227_jliUAI/bvm_sources_C1.html) · [C1 路径](results/20261211_122227_jliUAI/local_path_C1.html) · [列输出](results/20261211_122227_jliUAI/res.html) · [输入及校验](evidence/20261211_122227_jliUAI/run_qa.json)。
