# COL0_ALL1_R0123_J1211

四列均为 J1211，末端各接 2 Ω。目标权重按 R0→R3、每行 C0→C3 为 1000/1000/1000/1000。输入为 1111（R0→R3），登记预期为 (4,0,0,0)（C0→C3）。

15 ps 真实全局清零，65/115/165/215 ps 依次写 R0C0/R1C0/R2C0/R3C0，写总源 ±400 µA，1/9/1 ps。265 ps 同时启动选中行的独立 SE 源，每行 480 µA、1/5/1 ps，350 ps 结束。四个 C0 来源均采样。

编辑 stimulus.inc 修改 PWL，编辑 deck.cir 修改连接、.tran 或 .print，器件参数在 sources_work/。从本目录执行，实际输入、CSV、九份经典 HTML 和日志存于 results/ 下的新目录。
```bash
bash run.sh --html
bash run.sh --html-only results/<run_id>
```

本次 [运行目录](results/20261211_113235_mTqR5b/) · [R2C0、R3C0](results/20261211_113235_mTqR5b/bvm_sources.html) · [C0 路径](results/20261211_113235_mTqR5b/local_path_C0.html) · [列输出](results/20261211_113235_mTqR5b/res.html) · [输入及校验](evidence/20261211_113235_mTqR5b/run_qa.json)。
