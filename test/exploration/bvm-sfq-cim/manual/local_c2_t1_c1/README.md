# 完整 C2 Local → C1 T1，第一批单次读取

保留完整 4×4 共享阵列和四条 J1221 Local 链。C0/C2/C3 各接 2 Ω；OUT_C1 直接连接唯一 XT1_C1.I。三个偏置电压源在 0–10 ps 从 0 上升至 1.8 mV 后保持。单次触发电压源经串联 2 Ω、dcsfq2、jtl2 到 CLK。SUM 沿用历史两级 jtl2 再接 12 Ω 的缓冲接法；CARRY 的独立两级 jtl2 与 12 Ω 观察负载是本轮新增接法。

权重目标全 1。15 ps 全局清零，65/115/165/215 ps 分别写 R0/R1/R2/R3，每条激活的 WL/BL 幅值 ±400 µA、1/9/1 ps。单次行 SE 读槽为 265–272 ps；触发电压源为 315–319 ps、1.2 mV、1/2/1 ps。查看实际到达请用 V(CLK_C1)。所有页面保留全程样本；读前 245–260 ps 可查看 I(L9)、T1 各结相位、数据和 S/C 引脚。

[源身份及模型引用](SOURCE_MANIFEST.json) · [68 路实际探针的端点与用途](PROBE_MAP.csv)。刺激页含实际总源和时钟触发，res.html 含各列及缓冲输出，t1_c1.html 包含原始与缓冲后 S/C、实际 CLK 和 T1 内部状态，local_path_c1.html 包含 C1 四个单元的 QB BJ1/BJ3、末级 CB 双相位与 OUT_C1；bvmc0～3 按列展示四格 L_M2。各 case 的 README 提供可复制命令。

## 运行与归档

实际求解输入提交为 `98957bbecb7852cb92353f21c850d500f156c6b9`。每组 36,499 个存盘样点，69 列。时间从 0 到 364.99 ps，保留 0.17→0.19 ps 的原生存盘间隔。245–260 ps 读前窗口按左闭右开计有 1,500 个样点。七次求解和绘图退出码均为 0；以下 N/Carry/Sum 仅为预先登记。

| case / 手动说明 | X | 理论 N / Carry / Sum | 本地运行目录 | 观测页 |
|---|---|---|---|---|
| [T1_C1_N0_X0000](T1_C1_N0_X0000/README.md) | 0000 | 0 / 0 / 0 | [20261211_152541_rs1eBi](T1_C1_N0_X0000/results/20261211_152541_rs1eBi/) | [T1](T1_C1_N0_X0000/results/20261211_152541_rs1eBi/t1_c1.html) · [C1 路径](T1_C1_N0_X0000/results/20261211_152541_rs1eBi/local_path_c1.html) · [列输出与缓冲后 S/C](T1_C1_N0_X0000/results/20261211_152541_rs1eBi/res.html) |
| [T1_C1_N1_X1000](T1_C1_N1_X1000/README.md) | 1000 | 1 / 0 / 1 | [20261211_152556_cZB1nE](T1_C1_N1_X1000/results/20261211_152556_cZB1nE/) | [T1](T1_C1_N1_X1000/results/20261211_152556_cZB1nE/t1_c1.html) · [C1 路径](T1_C1_N1_X1000/results/20261211_152556_cZB1nE/local_path_c1.html) · [列输出与缓冲后 S/C](T1_C1_N1_X1000/results/20261211_152556_cZB1nE/res.html) |
| [T1_C1_N1_X0001](T1_C1_N1_X0001/README.md) | 0001 | 1 / 0 / 1 | [20261211_152549_4LPppi](T1_C1_N1_X0001/results/20261211_152549_4LPppi/) | [T1](T1_C1_N1_X0001/results/20261211_152549_4LPppi/t1_c1.html) · [C1 路径](T1_C1_N1_X0001/results/20261211_152549_4LPppi/local_path_c1.html) · [列输出与缓冲后 S/C](T1_C1_N1_X0001/results/20261211_152549_4LPppi/res.html) |
| [T1_C1_N2_X1100](T1_C1_N2_X1100/README.md) | 1100 | 2 / 1 / 0 | [20261211_152613_hY4KN2](T1_C1_N2_X1100/results/20261211_152613_hY4KN2/) | [T1](T1_C1_N2_X1100/results/20261211_152613_hY4KN2/t1_c1.html) · [C1 路径](T1_C1_N2_X1100/results/20261211_152613_hY4KN2/local_path_c1.html) · [列输出与缓冲后 S/C](T1_C1_N2_X1100/results/20261211_152613_hY4KN2/res.html) |
| [T1_C1_N2_X0011](T1_C1_N2_X0011/README.md) | 0011 | 2 / 1 / 0 | [20261211_152607_djiKMf](T1_C1_N2_X0011/results/20261211_152607_djiKMf/) | [T1](T1_C1_N2_X0011/results/20261211_152607_djiKMf/t1_c1.html) · [C1 路径](T1_C1_N2_X0011/results/20261211_152607_djiKMf/local_path_c1.html) · [列输出与缓冲后 S/C](T1_C1_N2_X0011/results/20261211_152607_djiKMf/res.html) |
| [T1_C1_N3_X1110](T1_C1_N3_X1110/README.md) | 1110 | 3 / 1 / 1 | [20261211_152620_slBGym](T1_C1_N3_X1110/results/20261211_152620_slBGym/) | [T1](T1_C1_N3_X1110/results/20261211_152620_slBGym/t1_c1.html) · [C1 路径](T1_C1_N3_X1110/results/20261211_152620_slBGym/local_path_c1.html) · [列输出与缓冲后 S/C](T1_C1_N3_X1110/results/20261211_152620_slBGym/res.html) |
| [T1_C1_N4_X1111](T1_C1_N4_X1111/README.md) | 1111 | 4 / 2 / 0 | [20261211_152628_Mi4ZQ9](T1_C1_N4_X1111/results/20261211_152628_Mi4ZQ9/) | [T1](T1_C1_N4_X1111/results/20261211_152628_Mi4ZQ9/t1_c1.html) · [C1 路径](T1_C1_N4_X1111/results/20261211_152628_Mi4ZQ9/local_path_c1.html) · [列输出与缓冲后 S/C](T1_C1_N4_X1111/results/20261211_152628_Mi4ZQ9/res.html) |

[各组 CSV/ZIP 字节数、SHA-256、运行证据路径](RUN_INDEX.csv)。每个 ZIP 仅存一个 raw.csv。旧接口参考为 [V9_analysis/deck.cir](../../../sfq_clock_two_read_v1/final_runs/V9_analysis/deck.cir)，重点为 D0 的 T1 偏置、时钟串联电阻和转换链、SUM 的双级缓冲。

## T1 连续读出／复位验证

[单次连续运行 20261211_154548_vD1RhQ](T1_C1_READ_RESET_REPEAT/README.md)。读取前的数据选择依次为 1000、0000、1000，时钟触发源的三个起点为 315、365、465 ps。RUN_INDEX.csv 中该行的 X、N、Carry、Sum 均以斜杠分隔三个 read；N/Carry/Sum 是理论预期。
