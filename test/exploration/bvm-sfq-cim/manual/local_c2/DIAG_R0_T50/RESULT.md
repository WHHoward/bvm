# DIAG 首读，50 ps 操作间隔

本次输入在 results/20261210_190151_XLlouR。JoSIM 和绘图均退出 0。raw.csv 为 39,420,014 字节，31,499 个时间样本、93 列。实际网格从 0 到 314.99 ps，除原生的 0.17→0.19 ps 存盘间隔外均为 0.01 ps。全表有限，时间严格递增。12 条总源与实际 PWL 在存盘时刻的最大绝对电流差为 2.42×10⁻¹⁷ A 以内。

相同事件分别以各自的实际起点为零。初始化、四次写和首读均保留全阵列 L_M2 在相对 [−15,−5)、[30,45) ps 的均值、最小值、最大值和极差。首读前窗 16 格的两组均值最大绝对差为 6.812 nA（R2C3）。R0C0 的 QB BJ3 后窗均值减前窗均值为 +5.936×10⁻⁷ turn，参考为 +8.214×10⁻⁷ turn；相位单位为 rad/(2π)。

| 首读相对窗口 | C0 | C1 | C2 | C3 |
|---|---:|---:|---:|---:|
| 本次 [0,50) ps，最大绝对电压 nV | 7.524 | 4.634 | 4.617 | 4.325 |
| 参考 [0,50) ps，最大绝对电压 nV | 7.198 | 4.512 | 4.512 | 4.535 |
| 参考 [50,100) ps，最大绝对电压 nV | 0.2013 | 0.1121 | 0.1121 | 0.1134 |

[逐格储流](evidence/storage_windows.csv) · [首读电流和相位](evidence/first_read_path.csv) · [四列电压与分极性面积](evidence/first_read_outputs.csv) · [机械 QA、原始哈希及逐图字节数](evidence/run_qa.json)。所有积分只覆盖窗内实际样点。恢复程度和功能判位由用户与阿序审阅。

## 文件与归档

| 经典图 | 字节数 |
|---|---:|
| [stimulus.html](results/20261210_190151_XLlouR/stimulus.html) | 13,165,788 |
| [weights.html](results/20261210_190151_XLlouR/weights.html) | 17,229,202 |
| [bvm_read_R0.html](results/20261210_190151_XLlouR/bvm_read_R0.html) | 13,163,824 |
| [bvm_read_R1.html](results/20261210_190151_XLlouR/bvm_read_R1.html) | 11,710,137 |
| [bvm_read_R2.html](results/20261210_190151_XLlouR/bvm_read_R2.html) | 11,704,137 |
| [bvm_read_R3.html](results/20261210_190151_XLlouR/bvm_read_R3.html) | 13,135,799 |
| [local_path.html](results/20261210_190151_XLlouR/local_path.html) | 20,763,528 |
| [res.html](results/20261210_190151_XLlouR/res.html) | 7,653,453 |

八页已在离线 Chrome 打开并验证缩放和还原。[浏览器回执](evidence/browser_qa.json) · [两个归档包的大小与 SHA-256](handoff/PACKAGE_INDEX.csv)

## 经典 stacked 重画

[八页重画结果](results/20261210_190151_XLlouR/plots_SNqBGe/) · [逐页轨道、像素高度、浏览器检查及 HTML 包校验](evidence/stacked_redraw_qa.json)。重画使用本次实存的 31,499 个样点，每条曲线独占一行。
