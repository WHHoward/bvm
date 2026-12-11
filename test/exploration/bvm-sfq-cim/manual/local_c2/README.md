# C2 Local 手动实验

进入一个 case，编辑工作副本，再执行所需命令。各目录的 run.sh 指向[同一个脚本](run.sh)。

| case | 排程 |
|---|---|
| [DIAG_R0_T50_SE460_LOCAL](DIAG_R0_T50_SE460_LOCAL/README.md) | 350 ps，460 µA，四列 Local |
| [DIAG_R0_T50_SE480_LOCAL](DIAG_R0_T50_SE480_LOCAL/README.md) | 350 ps，480 µA，四列 Local |
| [DIAG_R0_T50_SE460_QB2OHM](DIAG_R0_T50_SE460_QB2OHM/README.md) | 350 ps，460 µA，每格 QB 独立 2 Ω |
| [DIAG_R0_T50](DIAG_R0_T50/README.md) | 50 ps 操作间隔，一次 R0 读取，315 ps 结束 |
| [DIAG](DIAG/README.md) | 原 DIAG 完整排程 |
| [U1](U1/README.md) | 原 U1 完整排程 |

```bash
bash run.sh                         # 只仿真
bash run.sh --html                  # 新仿真并生成该 case 的经典图
bash run.sh --html-only results/RUN # 对已有 CSV 出图，RUN 换为实际目录名
```

每次仿真自动创建 results/ 下的独立目录，保存网表、PWL、子电路、求解日志、退出状态、输入哈希和实际 CSV 列清单。只重画时，图写入指定结果下的新 plots_* 子目录。分组曲线可在共享脚本的 make_html() 内直接编辑。

此前 DIAG/U1 的[补探针记录](delivery/run_qa.json)和[归档清单](delivery/PACKAGE_INDEX.csv)仍对应各自历史输入快照。

[350 ps 同行三组对照、运行目录与归档清单](delivery/R0_T50_350ps.md)

[480 µA Local 四组补测、逐运行 HTML 与原始 CSV 索引](delivery/T50_SE480_FUNCTIONAL.md)

[C0 同列归并六组手动 case、运行和 HTML](delivery/COL0_ALL1.md)

[C0 三项与四项归并补测（四组）](delivery/COL0_ALL1.md#三项与四项归并补测)

[多列并行与混合权重固定测试：八组网表、运行和原始 CSV](delivery/MC_BATCH.md)

[全局清零后的逐行选择性写 1：四组 J1221 运行](delivery/RW_BATCH.md)

[权重一次装载、五轮连续读取：两组 J1221](delivery/RW_SEQ5.md)
