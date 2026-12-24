# CT-V6 · 单路等面积 PWL 驱动 JTL

[统一索引](INDEX.csv) · [单脉冲工程门槛](GATE.json) · [CT11 五个历史对照](CT11_REFERENCES.csv) · [静态工作点](STATIC.csv) · [静默端电压](QUIET.csv) · [同结相位与积分](ACTIVITY.csv) · [B1 至 B2 进位证据](CARRY.csv)

点击工况名打开诊断 JSON。按运行号在桌面「BVM 实验图集」搜索。Research Bridge 使用 lab.bvm.runs 下的 bridge_path。工程检查与物理判读分开记录，physical_review=PENDING。

## 电路与激励

以 [CT11 冻结记录](https://github.com/WHHoward/bvm/tree/6aea8966abe3bc4542ea64376ac21478819de8c3/research/run-index/CT_V5_20261224) 为基准，只删除 RCT_D 与 XCT_DC_D。V_D 正端为 CT_D_DRV，负端接地，连接 XCT_JTL_D 的输入 4，输出 5 经 CT_D_LINK 接单结 XLB_SJTL_3_C1，再进入 LB_T1_I_B1。I(V_D) 直接读电压源支路，不加测量元件。保留四个控制 DC/SFQ、全部外围负载及偏置。121 JJ，223 路信号，每组独立冷启动。

源高 1.033916924 mV，上升、保持、下降各 1 ps。S1 在 80 ps 预置，正式触发为 180 ps 及 180 + Δ。0.01 ps 步长，350 ps 终点，READ 等控制静默，SUM 读出与 READ 后状态均记 N/A。每组只发布 res.html、res_collision.html 和 res_junction.html。局部窗口 [165,300)，Collision 默认 [175,250)，所有动态样点均保留。

## 实测时间表

下表单位为 ps。末态为 [300,340) 的参考电流带标签，平台诊断仅供排查。候选间隔按各级独立测量，未把源间隔代入任何一级。

| 工况与诊断 | 运行号 | 源间隔 | B01 | B02 | BJ1 | B_J1 | B1 / B2 末态带 | 平台 | 图组 |
|---|---|---:|---:|---:|---:|---:|---|---|---|
| [CT12_NOCB_SINGLE_PWL_JTL_D1_S0](CT12_NOCB_SINGLE_PWL_JTL_D1_S0.json) | `20261224_222337_r6JDvO` | N/A | N/A | N/A | N/A | N/A | 1 / 0 | CONSISTENT | `plots_p4e0agmi` |
| [CT12_NOCB_SINGLE_PWL_JTL_D1_S1](CT12_NOCB_SINGLE_PWL_JTL_D1_S1.json) | `20261224_222413_Mrrp94` | N/A | N/A | N/A | N/A | N/A | 0 / 1 | CONSISTENT | `plots_hrqea5a_` |
| [CT12_NOCB_SINGLE_PWL_JTL_D2_S0_T20](CT12_NOCB_SINGLE_PWL_JTL_D2_S0_T20.json) | `20261224_222522_rK7Prt` | 20 | 20.0 | 20.01 | 20.02 | 20.2 | 0 / 1 | CONSISTENT | `plots_qujqp7gu` |
| [CT12_NOCB_SINGLE_PWL_JTL_D2_S1_T20](CT12_NOCB_SINGLE_PWL_JTL_D2_S1_T20.json) | `20261224_222558_jIxemM` | 20 | 20.0 | 20.0 | 19.97 | 19.8 | 1 / 1 | CONSISTENT | `plots_6r3rpj8h` |
| [CT12_NOCB_SINGLE_PWL_JTL_D2_S0_T10](CT12_NOCB_SINGLE_PWL_JTL_D2_S0_T10.json) | `20261224_222633_oZ9js4` | 10 | 10.01 | 10.01 | 10.01 | 10.12 | 0 / 1 | CONSISTENT | `plots_7yvf61w0` |
| [CT12_NOCB_SINGLE_PWL_JTL_D2_S1_T10](CT12_NOCB_SINGLE_PWL_JTL_D2_S1_T10.json) | `20261224_222707_ZFNLf0` | 10 | 10.01 | 10.01 | 10.01 | 9.84 | 1 / 1 | CONSISTENT | `plots_dptaqfc9` |
| [CT12_NOCB_SINGLE_PWL_JTL_D2_S0_T08](CT12_NOCB_SINGLE_PWL_JTL_D2_S0_T08.json) | `20261224_222742_0VlnNe` | 8 | 7.97 | 7.97 | 7.97 | 8.07 | 0 / 1 | CONSISTENT | `plots_s1zq0r0h` |
| [CT12_NOCB_SINGLE_PWL_JTL_D2_S1_T08](CT12_NOCB_SINGLE_PWL_JTL_D2_S1_T08.json) | `20261224_222817_X2vUFi` | 8 | 7.98 | 7.98 | 7.97 | 7.97 | 1 / 1 | CONSISTENT | `plots_8qat53ht` |
| [CT12_NOCB_SINGLE_PWL_JTL_D2_S0_T06](CT12_NOCB_SINGLE_PWL_JTL_D2_S0_T06.json) | `20261224_222851_BadW6l` | 6 | 6.03 | 6.02 | 5.91 | 6.42 | 0 / 1 | CONSISTENT | `plots_u8jkb2bu` |
| [CT12_NOCB_SINGLE_PWL_JTL_D2_S1_T06](CT12_NOCB_SINGLE_PWL_JTL_D2_S1_T06.json) | `20261224_222925_ppBAwx` | 6 | 6.03 | 6.07 | 5.99 | 6.75 | 1 / 1 | CONSISTENT | `plots_w_79yfpg` |
| [CT12_NOCB_SINGLE_PWL_JTL_D2_S0_T04](CT12_NOCB_SINGLE_PWL_JTL_D2_S0_T04.json) | `20261224_223000_EG2LSh` | 4 | 4.04 | 4.5 | 4.51 | 4.13 | 0 / 1 | CONSISTENT | `plots_npy4n1x0` |
| [CT12_NOCB_SINGLE_PWL_JTL_D2_S1_T04](CT12_NOCB_SINGLE_PWL_JTL_D2_S1_T04.json) | `20261224_223034_7m6qMb` | 4 | 4.04 | 4.51 | 4.61 | 4.16 | 1 / 1 | CONSISTENT | `plots__t4jbcqw` |

## 测量口径

- 每个源脉冲按 V(CT_D_DRV) 从上升起点到下降终点的 301 个原样点、实际秒值进行带符号梯形积分。记录 Wb 及相对于 Φ₀ = 2.067833848×10⁻¹⁵ Wb 的比值，容差 10⁻⁵ Φ₀。另存正式窗与预置窗总面积。活动正峰取连续 ≥0.30 mV 段内第一个最大值，负向采用反号同法。峰值时间不代替相位跨带时间。
- 逐级观测为 XCT_JTL_D 的 B01 (3→7)、B02 (6→8)，XLB_SJTL_3_C1 的 BJ1 (1→0)，XLB_T1_B1 的 B_J1 (N2→0)。各结独立连续展开原始 rad。预置 [75,150) 以 [50,75) 中位数为基准，正式 [165,330) 以 [150,165) 中位数为基准。对相对圈数加 0.5 后向下取整，记录带号变化的首个原样点、方向与时间。相位净变化与同一结同方向同一窗口的电压积分交叉核对。时间积分从窗口首样点到末样点，不插值。
- 两次正向跨带、无反向回跨、相位净增量和同结积分分别距两圈对应量不超过 0.20、两者残差不超过 0.03 圈时，记录第二次减第一次的原始时间差。其余双脉冲间隔记 UNKNOWN。每级分别检查，不在阶段之间填补时间。CT-V4 采用两个独立 CB 输入节点电压峰之差，不能等同于本表的同结跨带间隔。
- L9 空、满参考中心分别为 20.274 与 191.4931 µA。全窗样点均落在对应中心 ± 两中心间距的 1/3 内才给状态带，否则记 UNKNOWN。正式 COUNT [165,300)，积分 [165,330)，末态 [300,340)，另查 [340,350) 尾部。B_J11、各级 Carry 及 B2 的证据见 CARRY.csv。静默 Shift 检查沿用 CT-V5 经确认的源、实际输入与 BJ1 判据，BJ2 单列。
- STATIC.csv 按相同初态对照 CT11 单脉冲 raw，给出电流和原始相位各自的窗口最小值、中位数、最大值，电流差为 CT12 减 CT11。相位原值不直接相减。QUIET.csv 是节点对地电压绝对值上限。每个 JSON 还含两级输出电流极值、正负活动、逐结带符号面积、状态、电流和尾部标记。电流方向以 PROBE_MAP 为准。
- 这些特征不能单独确认 SFQ 接收、因果关系或连续安全间隔。双脉冲的 comparison_flags 仅为与理论的证据差异，不会中止其他工况。

[生成器](../../../tools/bvm_v2/ct_v6.py) · [测量脚本](../../../tools/bvm_v2/ct_v6_measure.py) · [索引脚本](../../../tools/bvm_v2/ct_v6_index.py)

在服务器 active 只读复算可运行 `../python/bin/python3 -I -B tools/bvm_v2/ct_v6_index.py <新输出目录>`。不会调用求解器。
