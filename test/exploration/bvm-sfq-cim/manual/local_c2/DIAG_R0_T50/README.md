# DIAG_R0_T50 手动实验

从仓库根目录进入本 case。编辑 stimulus.inc 里的 WL/BL/SE 总源幅值和 PWL 绝对时间；脉宽由各段拐点的时间差决定。器件参数和偏置在 sources_work/，仿真终点、连接和 .print 在 deck.cir。

```bash
cd test/exploration/bvm-sfq-cim/manual/local_c2/DIAG_R0_T50
bash run.sh --html
bash run.sh --html-only results/RUN
```

RUN 换为终端打印的实际结果目录名。只需仿真时执行 `bash run.sh`。绘图采用同一份 raw.csv；stimulus 是实际采集的总源电流，weights 是 16 格 L_M2 实际储流，bvm_read_R0～R3 是 C0 单元读出，local_path 是 C0 传播路径，res 是四列 OUT。横轴为秒，原始相位 rad 在图中显示为 rad/(2π)。

本轮目标位图（每行按 C0→C3）为 1000/0100/0010/0001，目标输入 X=1000。15 ps 初始化，65、115、165、215 ps 依次写四个对角格，265 ps 读 R0，315 ps 结束。写总源为 ±400 µA。19:01 运行的 R0 读总源为 460 µA；19:27 两次运行及其提交的工作副本为 480 µA。每次手改时，将 stimulus.inc 的尾部时间与 deck.cir 中的 .tran 一起核对。

[本次原始数据与八份经典图的目录](results/20261210_190151_XLlouR/) · [逐事件数值对照和 QA](RESULT.md)

[19:27 两次 480 µA 运行的记录与原始文件哈希](evidence/SE480_20261210_1927_runs.json)

[19:27 两个运行的证据包和经典图包校验清单](handoff/SE480_20261210_1927_PACKAGE_QA.json)。证据包中两个运行目录各自保存输入和日志，两组 raw.csv 共用 shared/raw.csv（逐字节一致）。
