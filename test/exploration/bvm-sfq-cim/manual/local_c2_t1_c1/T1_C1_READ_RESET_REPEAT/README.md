# T1 连续读出／复位验证

继承 T1_C1_N1_X1000，保持完整 4×4 J1221 Local、C1→T1 直连、其余三列的 2 Ω 负载、三路 T1 偏置，以及实际时钟链和两条输出缓冲链。W 的四行目标均为 1111。15 ps 全局清零，65/115/165/215 ps 逐行写入，226 ps 后 WL/BL 总源为零。一次连续瞬态至 550 ps，标称步长 0.01 ps。

| read | R0 SE 数据脉冲（ps） | 触发源脉冲（ps） | 理论 SUM | 理论 CARRY |
|---|---|---|---:|---:|
| 1 | 265–272，X=1000 | 315–319 | 1 | 0 |
| 2 | 无，X=0000 | 365–369 | 0 | 0 |
| 3 | 415–422，X=1000 | 465–469 | 1 | 0 |

数据源为 480 µA、1/5/1 ps，R1～R3 始终保持零源。时钟触发源为 1.2 mV、1/2/1 ps，三次均经 2 Ω、dcsfq2、jtl2 到 CLK。实际 CLK 用 V(CLK_C1) 观察。复位行为待判读；网表内没有轮间强制复位。t1_c1.html 覆盖连续全程的 L9 电流、关键结相位、CLK、原始和缓冲 S/C。stimulus.html 提供外部触发与写读激励。

从仓库根目录运行：
```bash
cd test/exploration/bvm-sfq-cim/manual/local_c2_t1_c1/T1_C1_READ_RESET_REPEAT
bash run.sh --html
```
编辑 deck.cir、stimulus.inc 或 sources_work/ 后，可在此目录开始一次独立运行。只重画用 `bash run.sh --html-only results/RUN`。

本次 run ID 为 20261211_154548_vD1RhQ。输入提交 `15c37c712a632f2b1decd26b1fa02cda6d751981`。求解及绘图退出码均为 0。CSV 为 54,998 行 × 69 列，实际首末样点为 0 和 549.98 ps。

[实际 CLK、L9 和 S/C](results/20261211_154548_vD1RhQ/t1_c1.html) · [数据与触发源](results/20261211_154548_vD1RhQ/stimulus.html) · [全部本地文件](results/20261211_154548_vD1RhQ/) · [输入哈希及机械 QA](evidence/20261211_154548_vD1RhQ/run_qa.json)
