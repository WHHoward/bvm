# DIAG_R1_T50_SE480_LOCAL

目标权重（各行 C0→C3）为 1000 / 0100 / 0010 / 0001，输入（R0→R3）为 0100。登记预期（C0→C3）为 (0, 1, 0, 0)。整行与列链的详细探针分别对应 R1、C1，目标单元为 R1C1。读取时每条选中行使用独立 480 µA 总源。

在本目录编辑 stimulus.inc（PWL）、deck.cir（连接、.tran、.print）或 sources_work/（器件参数）。运行结果与实际输入快照保存在独立的 results/ 子目录。

```bash
bash run.sh --html
bash run.sh --html-only results/RUN
```

本次运行 [20261210_213701_qkjwhc](results/20261210_213701_qkjwhc/)。[探针列清单](evidence/20261210_213701_qkjwhc/probe_manifest.csv) · [实际输入、原始文件哈希和机械记录](evidence/20261210_213701_qkjwhc/run_qa.json)。
