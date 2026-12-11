# C2 J1221 Local 与六位 T1 进位路径

C0…C3 位权为 1、2、4、8，B4、B5 位权为 16、32。Local 的整个共享网络及各列末级 CB 保留；四个列末原 2 Ω 负载由后级输入取代。C0 的 OUT_C0 直接接 T1_B0.I。六个 T1 使用上轮 C1 版冻结单元；每一级三路 1.8 mV 偏置均在 10 ps 到位。

| 目标级 | Carry 路径 | Local 数据与 T1 输入 |
|---|---|---|
| B0 | 无 | OUT_C0 → XT1_B0.I |
| B1、B2、B3（i 为目标位） | C_B(i−1) → XSJTL_CARRY_Bi → CARRY_MID_Bi → XCB_CARRY_Bi → CARRY_IN_Bi | OUT_Ci 和 CARRY_IN_Bi 分别进 XMERGE_Bi 的 a、b，q → T1_I_Bi → XT1_Bi.I |
| B4、B5 | C_B(i−1) → XSJTL_CARRY_Bi → CARRY_MID_Bi → XCB_CARRY_Bi → T1_I_Bi | 仅进位，CB 输出连本级 T1.I |

五段进位各 1 个 sJTL 和 1 个 CB。采用旧乘法器的 Carry 分支次序及其真实三端 THmitll_MERGE 单元组合成此批固定拓扑；三个汇合器的两个输入是不同电气节点。见 [旧阵列 CBU 说明](../../../bvm-4x4-diagonal-array-v1-20261009/README.md) 和 [V9 Carry 接线](../../../sfq_clock_two_read_v1/final_runs/V9_analysis/deck.cir)。每个 S 引脚经独立两级 jtl2 后接 12 Ω；最高位 C_B5 也经独立两级 jtl2 接 12 Ω，保留原始和缓冲后观察。其余 C 引脚的实际负载为下一级 Carry 支路。

15 ps 全局负向清零；65、115、165、215 ps 各选一行 WL，与目标 1 所在列的 BL 同步正写。幅值均为每条源线 ±400 µA、1/9/1 ps。全零组各行写槽仍有选行 WL，BL 在清零后静默。265 ps 单次按行读，选中行各 480 µA、1/5/1 ps。六个独立触发源均于 400 ps 起跳，1.2 mV、1/2/1 ps，各经 2 Ω 串阻 → dcsfq2 → jtl2 到实际 CLK_Bi。0.01 ps 步长、480 ps 停止，read 前 L9 和 J4/J5/J9/J11 全程采集。400 ps 是源触发时刻；时序和算术结果待人工判读。

[源身份](SOURCE_MANIFEST.json) · [探针方向与图页](PROBE_MAP.csv)。res.html 自上而下展示 B0 至 B5 的缓冲 SUM，再列出末级 Carry。各 t1_Bi.html 展示该位 I、实际 CLK、S、C、L9 和内部相位；carry_to_Bi.html 显示对应进位链。Local 最末级 CB 的 BJ1、BJ2 均保留。全部页面共享单次完整 raw.csv。

## 执行记录

输入提交 `ca3e71effcec81d9d05ed9f127e3a74acd2ce730`。各 case 仅执行一次；表中的 Y 与六位串均为理论登记。

| 工况 | W（R0→R3，行内 C0→C3） | X | 预期 Y / B5→B0 | run ID / 本地目录 | 观测入口 |
|---|---|---|---|---|---|
| [ACC6_Y00_U0_X1111](ACC6_Y00_U0_X1111/README.md) | 0000/0000/0000/0000 | 1111 | 0 / 000000 | [20261211_160736_AdTkvp](ACC6_Y00_U0_X1111/results/20261211_160736_AdTkvp/) | [六位 SUM](ACC6_Y00_U0_X1111/results/20261211_160736_AdTkvp/res.html) · [Local 末端](ACC6_Y00_U0_X1111/results/20261211_160736_AdTkvp/local_outputs.html) · [B5 读出前后](ACC6_Y00_U0_X1111/results/20261211_160736_AdTkvp/t1_B5.html) |
| [ACC6_Y15_ALL1_X1000](ACC6_Y15_ALL1_X1000/README.md) | 1111/1111/1111/1111 | 1000 | 15 / 001111 | [20261211_160758_awcCVj](ACC6_Y15_ALL1_X1000/results/20261211_160758_awcCVj/) | [六位 SUM](ACC6_Y15_ALL1_X1000/results/20261211_160758_awcCVj/res.html) · [Local 末端](ACC6_Y15_ALL1_X1000/results/20261211_160758_awcCVj/local_outputs.html) · [B5 读出前后](ACC6_Y15_ALL1_X1000/results/20261211_160758_awcCVj/t1_B5.html) |
| [ACC6_Y30_CHECKER_X1111](ACC6_Y30_CHECKER_X1111/README.md) | 1010/0101/1010/0101 | 1111 | 30 / 011110 | [20261211_160817_O7Rm2p](ACC6_Y30_CHECKER_X1111/results/20261211_160817_O7Rm2p/) | [六位 SUM](ACC6_Y30_CHECKER_X1111/results/20261211_160817_O7Rm2p/res.html) · [Local 末端](ACC6_Y30_CHECKER_X1111/results/20261211_160817_O7Rm2p/local_outputs.html) · [B5 读出前后](ACC6_Y30_CHECKER_X1111/results/20261211_160817_O7Rm2p/t1_B5.html) |
| [ACC6_Y49_STAIR_X1111](ACC6_Y49_STAIR_X1111/README.md) | 1111/0111/0011/0001 | 1111 | 49 / 110001 | [20261211_160839_q57Vpp](ACC6_Y49_STAIR_X1111/results/20261211_160839_q57Vpp/) | [六位 SUM](ACC6_Y49_STAIR_X1111/results/20261211_160839_q57Vpp/res.html) · [Local 末端](ACC6_Y49_STAIR_X1111/results/20261211_160839_q57Vpp/local_outputs.html) · [B5 读出前后](ACC6_Y49_STAIR_X1111/results/20261211_160839_q57Vpp/t1_B5.html) |
| [ACC6_Y60_ALL1_X1111](ACC6_Y60_ALL1_X1111/README.md) | 1111/1111/1111/1111 | 1111 | 60 / 111100 | [20261211_160858_EII37D](ACC6_Y60_ALL1_X1111/results/20261211_160858_EII37D/) | [六位 SUM](ACC6_Y60_ALL1_X1111/results/20261211_160858_EII37D/res.html) · [Local 末端](ACC6_Y60_ALL1_X1111/results/20261211_160858_EII37D/local_outputs.html) · [B5 读出前后](ACC6_Y60_ALL1_X1111/results/20261211_160858_EII37D/t1_B5.html) |

每组 47,999 个实际时间样点，150 列，0 至 479.99 ps，时间严格递增、数值有限。六个 CLK 分别保留实际引脚的连续波形，触发前 [390,400) ps 有 1,000 个样点。求解与绘图退出码均为 0。全部 80 份本地 HTML 的输入数据已按曲线核对。[每组 raw/ZIP 大小、SHA-256、输入提交及运行证据](RUN_INDEX.csv)
