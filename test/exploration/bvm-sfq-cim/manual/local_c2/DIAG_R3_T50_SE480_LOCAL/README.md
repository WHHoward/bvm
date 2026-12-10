# DIAG_R3_T50_SE480_LOCAL

目标权重（各行 C0→C3）为 1000 / 0100 / 0010 / 0001，输入（R0→R3）为 0001。登记预期（C0→C3）为 (0, 0, 0, 1)。整行与列链的详细探针分别对应 R3、C3，目标单元为 R3C3。读取时每条选中行使用独立 480 µA 总源。

在本目录编辑 stimulus.inc（PWL）、deck.cir（连接、.tran、.print）或 sources_work/（器件参数）。运行结果与实际输入快照保存在独立的 results/ 子目录。

```bash
bash run.sh --html
bash run.sh --html-only results/RUN
```
