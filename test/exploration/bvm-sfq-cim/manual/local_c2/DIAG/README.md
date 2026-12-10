# DIAG 手动实验

从仓库根目录进入本目录，编辑后运行。每次的实际输入、CSV、日志和经典 HTML 都在终端打印的独立结果目录中。

```bash
cd test/exploration/bvm-sfq-cim/manual/local_c2/DIAG
bash run.sh
```

- 改 SE 幅值和脉宽：编辑 stimulus.inc 中对应的 I_SE_R0～I_SE_R3 行。PWL 时间为绝对 ps；例如从 t 起的四个拐点 t、t+1、t+6、t+7 对应 1/5/1 ps。每个被选行的 460u 是整行总源。
- 改器件：编辑 sources_work/ 下的 BVM、QB、sJTL、CB 或 JJ 模型。偏置在相应子电路中。新增 include 放进 sources_work/，使用相对路径。
- 改观测与绘图：在 deck.cir 增减 .print，在 plot_signals.txt 每行写一个要显示的完整 CSV 列名。经典图横轴为秒，原始相位为 rad，图上显示 rad/(2π)。

只重画已有 CSV（将 RUN 换成终端打印的目录名）：

```bash
bash plot.sh results/RUN/raw.csv results/RUN/res_classic.html
```

第三个参数可指定另一份曲线清单，用于 C0 专题图。工具默认使用仓库 build/josim-cli 和 scripts/josim-plot2.py，路径可在脚本开头或环境变量 JOSIM、PLOTTER 中设置。仿真和绘图状态见结果目录 run.txt，详细日志分别为 josim.log 与 plot.log。
