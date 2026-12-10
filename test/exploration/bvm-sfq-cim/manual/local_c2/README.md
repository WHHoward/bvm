# C2 Local 手动网表

选择 [DIAG](DIAG/README.md) 或 [U1](U1/README.md)。进入 case 目录后，编辑 stimulus.inc、deck.cir 或 sources_work/ 内的子电路，执行：

```bash
bash run.sh
```

结果位于该 case 的 results/ 下。已有 CSV 可独立出图：

```bash
bash plot.sh results/RUN/raw.csv results/RUN/res_classic.html
```

plot_signals.txt 控制默认曲线。可通过第三个参数换一份曲线清单。各次执行的 inputs.sha256 记录实际输入和绘图设置，probe_manifest.csv 取自实际 CSV 表头。本批观测复现的依据见 [预检说明](PREFLIGHT.md)。

本轮 DIAG、U1 补探针复现的行列数、输入身份和逐通道差值见[执行记录](delivery/run_qa.json)。[经典图浏览器检查](delivery/result_browser_qa.json)

[本轮三个交付包的字节数和 SHA-256](delivery/PACKAGE_INDEX.csv)
