# DIAG 手动实验

从仓库根目录进入本 case。编辑 stimulus.inc 里的 WL/BL/SE 总源幅值和 PWL 绝对时间；脉宽由各段拐点的时间差决定。器件参数和偏置在 sources_work/，仿真终点、连接和 .print 在 deck.cir。

```bash
cd test/exploration/bvm-sfq-cim/manual/local_c2/DIAG
bash run.sh --html
bash run.sh --html-only results/RUN
```

RUN 换为终端打印的实际结果目录名。只需仿真时执行 `bash run.sh`。绘图采用同一份 raw.csv；stimulus 是实际采集的总源电流，weights 是 16 格 L_M2 实际储流，bvm_read_R0～R3 是 C0 单元读出，local_path 是 C0 传播路径，res 是四列 OUT。横轴为秒，原始相位 rad 在图中显示为 rad/(2π)。
