# COL0_ALL1_R23_J1211

目标行位图均为 1000（C0→C3），输入为 0011（R0→R3），四列均为 J1211，列末端接 2 Ω。登记预期为 (2,0,0,0)。R2C0、R3C0 均保留详细观测。

编辑 stimulus.inc 修改 PWL，编辑 deck.cir 修改连接、.tran 或 .print，器件参数在 sources_work/。从本目录运行，输入快照、CSV、七份本地 HTML 和日志保存在新建的 results/ 子目录。

```bash
bash run.sh --html
bash run.sh --html-only results/RUN
```

本次 [运行目录](results/20261211_105053_wtBc8F/) · [双来源](results/20261211_105053_wtBc8F/bvm_sources.html) · [C0 路径](results/20261211_105053_wtBc8F/local_path_C0.html) · [列输出](results/20261211_105053_wtBc8F/res.html) · [输入及校验](evidence/20261211_105053_wtBc8F/run_qa.json)。
