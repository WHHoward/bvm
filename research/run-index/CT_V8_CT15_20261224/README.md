# CT-V8 · CT15 双独立 PWL 与双 CB 输入

[28 组统一索引](INDEX.csv) · [四组单输入工程检查](GATE.json) · [两路主峰、半高宽和单路参考差](INPUTS.csv) · [CT-V4 对照](HISTORY.csv)

- [公共节点守恒检查](BALANCE.csv) · [相邻候选峰分段](SEGMENTS.csv) · [候选峰对、半高宽与谷值](COMMON_PAIRS.csv)
- [同结相位与积分](JUNCTIONS.csv) · [驱动和接收节点](NODES.csv) · [支路电流极值](CURRENTS.csv) · [静态工作点](STATIC.csv)
- [网表生成与预检](../../../tools/bvm_v2/ct_v8.py) · [只读测量](../../../tools/bvm_v2/ct_v8_measure.py) · [复算索引](../../../tools/bvm_v2/ct_v8_index.py)

每行工况链接到诊断 JSON。按运行号在桌面「BVM 实验图集」打开，Research Bridge 根为 lab.bvm.runs，
路径见 INDEX.csv。所有相位、峰值和积分均为模拟证据，physical_review=PENDING。

时间单位 ps。UNKNOWN 表示未取得可可靠配对的间隔，N/A 表示单路条件不适用。

### 单脉冲参考

| 工况与诊断 | 运行号 | 源 Δ | CB Δ | 半高交集 | 归一化重叠 | T1 Δ | B1/B2 末态带 | 图组 |
|---|---|---:|---:|---:|---:|---:|---|---|
| [CT15_DUAL_PWL_CB_D1_S0](CT15_DUAL_PWL_CB_D1_S0.json) | `20261224_235910_IuDTq8` | N/A | N/A | N/A | N/A | N/A | 1/0 | `plots_cm0c85v3` |
| [CT15_DUAL_PWL_CB_D1_S1](CT15_DUAL_PWL_CB_D1_S1.json) | `20261224_235948_nT2KUs` | N/A | N/A | N/A | N/A | N/A | 0/1 | `plots_rdkkvqx8` |
| [CT15_DUAL_PWL_CB_C1_S0](CT15_DUAL_PWL_CB_C1_S0.json) | `20261225_000025_5mEnqF` | N/A | N/A | N/A | N/A | N/A | 1/0 | `plots_128vbnj7` |
| [CT15_DUAL_PWL_CB_C1_S1](CT15_DUAL_PWL_CB_C1_S1.json) | `20261225_000102_1hmmuW` | N/A | N/A | N/A | N/A | N/A | 0/1 | `plots_a2i5l8nm` |

### S0

| 工况与诊断 | 运行号 | 源 Δ | CB Δ | 半高交集 | 归一化重叠 | T1 Δ | B1/B2 末态带 | 图组 |
|---|---|---:|---:|---:|---:|---:|---|---|
| [CT15_DUAL_PWL_CB_D2_S0_T0000FS](CT15_DUAL_PWL_CB_D2_S0_T0000FS.json) | `20261225_000219_K4QqXR` | 0.00 | 0.00 | 2.294 | 1.000 | 11.38 | 0/1 | `plots_e8qzabpj` |
| [CT15_DUAL_PWL_CB_D2_S0_T0500FS](CT15_DUAL_PWL_CB_D2_S0_T0500FS.json) | `20261225_000256_ZMAgKo` | 0.50 | 0.43 | 1.784 | 0.851 | 11.43 | 0/1 | `plots_b0op5k2i` |
| [CT15_DUAL_PWL_CB_D2_S0_T1000FS](CT15_DUAL_PWL_CB_D2_S0_T1000FS.json) | `20261225_000331_xDelm5` | 1.00 | 0.85 | 1.278 | 0.711 | 11.62 | 0/1 | `plots_gvxfjx_8` |
| [CT15_DUAL_PWL_CB_D2_S0_T1500FS](CT15_DUAL_PWL_CB_D2_S0_T1500FS.json) | `20261225_000406_U0oWl9` | 1.50 | 1.26 | 0.800 | 0.575 | 12.03 | 0/1 | `plots_3jxvww3i` |
| [CT15_DUAL_PWL_CB_D2_S0_T2000FS](CT15_DUAL_PWL_CB_D2_S0_T2000FS.json) | `20261225_000443_Z1NLxp` | 2.00 | 1.68 | 0.351 | 0.460 | 12.83 | 0/1 | `plots_wpng8le1` |
| [CT15_DUAL_PWL_CB_D2_S0_T2500FS](CT15_DUAL_PWL_CB_D2_S0_T2500FS.json) | `20261225_000518_3lRe61` | 2.50 | 2.13 | 0.000 | 0.303 | UNKNOWN | 1/0 | `plots_w8zc5_fc` |
| [CT15_DUAL_PWL_CB_D2_S0_T3000FS](CT15_DUAL_PWL_CB_D2_S0_T3000FS.json) | `20261225_000554_9O1I9C` | 3.00 | 2.60 | 0.000 | 0.239 | UNKNOWN | 1/0 | `plots_lxlddrkk` |
| [CT15_DUAL_PWL_CB_D2_S0_T3500FS](CT15_DUAL_PWL_CB_D2_S0_T3500FS.json) | `20261225_000629_Amrfxq` | 3.50 | 3.07 | 0.000 | 0.203 | UNKNOWN | 1/0 | `plots_23ehu_f3` |
| [CT15_DUAL_PWL_CB_D2_S0_T4000FS](CT15_DUAL_PWL_CB_D2_S0_T4000FS.json) | `20261225_000704_PM3R64` | 4.00 | 3.56 | 0.000 | 0.189 | UNKNOWN | 1/0 | `plots_krzdza8c` |
| [CT15_DUAL_PWL_CB_D2_S0_T6000FS](CT15_DUAL_PWL_CB_D2_S0_T6000FS.json) | `20261225_000739_jdIDaf` | 6.00 | 5.66 | 0.000 | 0.204 | 4.57 | 0/1 | `plots_3gviyfzz` |
| [CT15_DUAL_PWL_CB_D2_S0_T8000FS](CT15_DUAL_PWL_CB_D2_S0_T8000FS.json) | `20261225_000814_rTiZV8` | 8.00 | 8.20 | 0.000 | 0.210 | 9.09 | 0/1 | `plots_pufjcx4y` |
| [CT15_DUAL_PWL_CB_D2_S0_T20000FS](CT15_DUAL_PWL_CB_D2_S0_T20000FS.json) | `20261225_000850_06532S` | 20.00 | 20.02 | 0.000 | 0.130 | 21.37 | 0/1 | `plots_fh2y5m6f` |

### S1

| 工况与诊断 | 运行号 | 源 Δ | CB Δ | 半高交集 | 归一化重叠 | T1 Δ | B1/B2 末态带 | 图组 |
|---|---|---:|---:|---:|---:|---:|---|---|
| [CT15_DUAL_PWL_CB_D2_S1_T0000FS](CT15_DUAL_PWL_CB_D2_S1_T0000FS.json) | `20261225_000926_K3O9uV` | 0.00 | 0.00 | 2.305 | 1.000 | UNKNOWN | 0/1 | `plots_p0dx2c9d` |
| [CT15_DUAL_PWL_CB_D2_S1_T0500FS](CT15_DUAL_PWL_CB_D2_S1_T0500FS.json) | `20261225_001001_jOZP9k` | 0.50 | 0.44 | 1.796 | 0.837 | UNKNOWN | 0/1 | `plots_q4jhzbrn` |
| [CT15_DUAL_PWL_CB_D2_S1_T1000FS](CT15_DUAL_PWL_CB_D2_S1_T1000FS.json) | `20261225_001037_iDCdVs` | 1.00 | 0.85 | 1.290 | 0.685 | UNKNOWN | 0/1 | `plots_1jusk_25` |
| [CT15_DUAL_PWL_CB_D2_S1_T1500FS](CT15_DUAL_PWL_CB_D2_S1_T1500FS.json) | `20261225_001112_bTavo9` | 1.50 | 1.26 | 0.813 | 0.536 | UNKNOWN | 0/1 | `plots_ukn9xrk9` |
| [CT15_DUAL_PWL_CB_D2_S1_T2000FS](CT15_DUAL_PWL_CB_D2_S1_T2000FS.json) | `20261225_001148_QJOQC3` | 2.00 | 1.68 | 0.366 | 0.412 | UNKNOWN | 0/1 | `plots_zanupkgy` |
| [CT15_DUAL_PWL_CB_D2_S1_T2500FS](CT15_DUAL_PWL_CB_D2_S1_T2500FS.json) | `20261225_001223_opOHDY` | 2.50 | 2.12 | 0.000 | 0.322 | UNKNOWN | 0/1 | `plots_r0oefwlz` |
| [CT15_DUAL_PWL_CB_D2_S1_T3000FS](CT15_DUAL_PWL_CB_D2_S1_T3000FS.json) | `20261225_001259_gog5in` | 3.00 | 2.59 | 0.000 | 0.255 | UNKNOWN | 0/1 | `plots_2xob1fjg` |
| [CT15_DUAL_PWL_CB_D2_S1_T3500FS](CT15_DUAL_PWL_CB_D2_S1_T3500FS.json) | `20261225_001336_9RRUCj` | 3.50 | 3.07 | 0.000 | 0.208 | UNKNOWN | 0/1 | `plots_wz914kgt` |
| [CT15_DUAL_PWL_CB_D2_S1_T4000FS](CT15_DUAL_PWL_CB_D2_S1_T4000FS.json) | `20261225_001412_o2Qs82` | 4.00 | 3.56 | 0.000 | 0.175 | UNKNOWN | 0/1 | `plots_cd1sojnq` |
| [CT15_DUAL_PWL_CB_D2_S1_T6000FS](CT15_DUAL_PWL_CB_D2_S1_T6000FS.json) | `20261225_001448_ILDA3k` | 6.00 | 5.76 | 0.000 | 0.172 | 4.36 | 1/1 | `plots_eb_gng3h` |
| [CT15_DUAL_PWL_CB_D2_S1_T8000FS](CT15_DUAL_PWL_CB_D2_S1_T8000FS.json) | `20261225_001524_XIWCz9` | 8.00 | 8.06 | 0.000 | 0.189 | 7.68 | 1/1 | `plots_qb8n8d87` |
| [CT15_DUAL_PWL_CB_D2_S1_T20000FS](CT15_DUAL_PWL_CB_D2_S1_T20000FS.json) | `20261225_001600_dkOnzy` | 20.00 | 19.99 | 0.000 | 0.129 | 18.67 | 1/1 | `plots_4j6xvmxf` |

## 电路与时序

从 CT08_FINE_S0_M07 / 20261224_194835_a7MG4a 冻结输入取出 134 JJ 电路。仅去除两路 2 Ω 前置电阻和两只主动 dcsfq2。
保留两路 jtl2、末级 sJTL、Data/Carry CB、静默 Shift CB、两级 T1 及原负载。共 128 JJ，214 路信号。
四个控制转换器、八份器件源文件和偏置不变。每组独立冷启动，0.01 ps 步长，350 ps 终点。S1 在 80 ps 经 Data 预置。
两路分别在 CT_D_DRV、CT_C_DRV 施加 1.033916924 mV 的 1/1/1 ps 正向梯形电压。零间隔也为两个单面积源。
READ、SHIFT、DONE、SAMPLE 静默。SUM 读出、READ 后清零记 N/A。

完整概览 res.html，res_collision.html 和 res_junction.html 覆盖 [165,300) ps，初始视口 175–235 ps。
Collision 顶部青色实线为 Data，橙色虚线为 Carry。它们和下方两条独立电压轨迹使用逐点相同的数据，未对电压求和。
历史数据采用原始页面与原采样，未重跑。半开时间窗内按原始采样读取，没有平滑、插值重采样或抽点。

## 三种时间口径

1. 源间隔为 Carry 相对 Data 的 PWL 上升起点差。双路 Data 固定在 180 ps。CB 实测间隔为 V(LB_TS_CARRY_B1) 峰时刻减 V(LB_LINK_3_C1) 峰时刻。单路表里的 delay 从各自的源时刻起算。双路的幅值、宽度和延迟差均取双路值减相同支路、同初态的单路值。
2. 节点对地电压的连续正负 0.30 mV 区段各取首个极值样点。shape 另外保留全部局部极大和极小值（连续恒值平台取首点）。主正峰取最高的 ≥0.30 mV 候选。若另一个峰达到最高的 80%，且中间谷低于较小峰的 80%，则不作唯一选择。FWHM 取该峰一半高度的连通区间，仅在两端相邻原始样点之间线性求交点，JSON 保留边界原始时间。无双边界或有不可区分主峰则记 UNKNOWN。
3. T1 间隔独立取 XLB_T1_B1.B_J1 相对初始基线的两次正向相位跨带时刻差。要求恰有两次正向、无反向跨带，净增量与同结积分各距两圈的偏差 ≤0.20 且残差 ≤0.03 圈。不能配对记 UNKNOWN。该标记不能单独证明成功接收。

半高宽交集为两区间交集持续时间，只有正时长才记重叠。对两路电压分别取正部并除以各自峰值，在正式诊断窗用原时间列梯形积分。
归一化重叠为逐点较小值的积分除以两路归一化积分中的较小者。它只表示形状的时间重叠。

## 方向与验证

- 预置 [75,150)，正式诊断 [165,330)，初态 [150,165)，末态 [300,340)，尾部 [340,350)。各 JJ 先独立展开相位，再以相应前窗的中位数归零。带号为 floor(相对圈数 + 0.5)，记录变化后首个原样点和方向。端点和支路方向按 PROBE_MAP。所有 Φ₀ 单位积分取实际秒值、首末所含样点、Φ₀ = 2.067833848×10⁻¹⁵ Wb。
- 公共 LB_T1_I_B1 节点电流残差为 Data、Carry、Shift 三个 CB 的 L4 之和减 T1.L1。三条 L4 均从 4 到 OUT，T1 的 L1 从 I 到 N1。BALANCE 中分全程与正式窗报告最大绝对残差，并附正式窗 RMS。电流单位 µA。
- BJ1 从 1 到 0，BJ2 从 2 到 3。L2 从 1 到 2，L3 从 3 到 4，L4 从 4 到 OUT。公共节点积分预测以 Φ₀ 为单位，取 n_BJ1 − n_BJ2 − (0.5 ΔI₂ + 0.5 ΔI₃ + 3.5 ΔI₄) × 10⁻¹⁸ / Φ₀，电感单位 pH，电流单位 µA。ΔI 取末减初。残差为实测减预测，分段亦采用相同端点。
- 公共节点 ≥0.30 mV 的各局部极大值均保留。以相邻峰之间最低的首个样点切分，分段共用边界，不丢时间步。COMMON_PAIRS 保存所有候选对及该对间最低点，只有最高两峰半高区间分离且第三峰低于第二峰 80% 时才标示唯一主峰对。其余候选仍可复核。boundary_index 从 0 起，对应 JSON 的 common.boundaries，含各结相位和电感电流。候选积分不强制对应事件。
- 工程门槛同时检查源、逐级驱动、CB 输入与 BJ1、B1、Carry 传播、B2、稳定窗和尾部，未受激 CB 的 BJ2 只记录。B1/B2 L9 采用 20.274 与 191.4931 µA 两中心，带半宽为中心距的 1/3。平台标记、末态带与理论列分开，未作物理分类。

## 历史对照

16 个匹配点中，B1/B2 末态电流带与旧记录不同的点为 S1、源间隔 +6 ps。
[CT15 本次记录](CT15_DUAL_PWL_CB_D2_S1_T6000FS.json) 的 B1/B2 为 1/1，
[CT08 对照](CT_V4/CT08_FINE_S1_P06.json) 为 0/1。两路峰间隔分别为 5.76 和 5.67 ps，
公共节点有符号积分分别为 2.00000 和 1.00591 Φ₀。这里仅列匹配条件下的数值差，不作机制归因。


CT-V4 中存在同初态和源间隔的 16 组均已匹配。HISTORY 的 focus 标识任务点名的十组。CT05/06 的初态、正式与末态分别按 [400,460)、[460,650)、[720,780)，CT08 与 CT15 使用相同压缩窗。
时序比较取相对本支路源时刻的延迟，变化量一律为 CT15 减历史。历史条目的 JSON 见 CT_V4 子目录。各阶段还保留原始相位、带符号电压积分与实测电流极值。新旧驱动边界不同，不据此作因果或等效判断。

在服务器 active 中用 `../python/bin/python3 -I -B tools/bvm_v2/ct_v8_index.py <新目录>` 可只读复算结构化记录，无求解器调用。

输入形状对照以各自端口主峰样点为零，在 [−6,+10) ps 取同一 0.01 ps 网格上的 1600 对采样，报告差值 RMS、最大绝对差和按各自主峰归一化后的 RMS。此对齐仅用于波形形状比较，不改变延迟、半高宽及重叠指标。
