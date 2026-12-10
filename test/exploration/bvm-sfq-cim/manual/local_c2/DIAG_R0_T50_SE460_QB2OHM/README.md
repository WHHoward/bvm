# DIAG_R0_T50_SE460_QB2OHM

每个 XBQ_RrCc 的 OUT 引脚直接连 OUT_RrCc，再经 R_TERM_RrCc 接地，r、c 均为 0 至 3。16 个终端各为 2 Ω。连接复用 C2_SW4X4_U1_A01。 写入由共享 WL/BL 完成，R0 目标权重为 1000，265 ps 只选 R0。标称 SE 行总源 460 µA，仿真至 350 ps。

进入本目录，改幅值或时间请编辑 stimulus.inc 中的 PWL；改器件和偏置请编辑 sources_work/；连接、.tran 和 .print 在 deck.cir。每次生成独立 results/ 子目录。
```bash
bash run.sh --html
bash run.sh --html-only results/RUN
```
第二条命令将 RUN 换为已有结果目录名。新增两页按 C0→C3 展示 R0 的分流、储流和读出路径。
