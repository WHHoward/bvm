# CT-V2 · CB–T1 双路竞争时间索引

[统一索引 CSV](INDEX.csv) · [CT-V1 历史记录](../CT_V1_20261224/README.md) · [只读复算脚本](../../../tools/bvm_v2/ct_v2_index.py)

16 个 CT06 新工况与 6 个 CT05 锚点按初态、目标 Δ 排列。时间单位为 ps。
每行的工况名链接到输入活动记录，提交链接到冻结输入。桌面「BVM 实验图集」按运行 ID 搜索，
Research Bridge 使用 `lab.bvm.runs` 根和 CSV 里的 `bridge_path`。原始波形、日志和图页在服务器。
所有工况的 `physical_review` 均为 `PENDING`。工程 QA 和平台检查不评价计数、进位或机理。

### S0 · 初态 0（ps）

| 工况与诊断 | 目标 Δ | Data 峰 | Carry 峰 | 实测 Δ | 运行 ID | 输入提交 | 图组 |
|---|---:|---:|---:|---:|---|---|---|
| [CT05_DC_S0_M20](../CT_V1_20261224/CT05_DC_S0_M20.json) | -20 | 524.74 | 504.73 | -20.01 | `20261224_180837_0zeNcY` | [795e5185](https://github.com/WHHoward/bvm/commit/795e5185aa296aefec51db9c87b80d5dc992686b) | `plots_kx811r2w` |
| [CT06_DC_S0_M08](CT06_DC_S0_M08.json) | -8 | 524.90 | 516.73 | -8.17 | `20261224_182639_tuEnns` | [cc8e87c0](https://github.com/WHHoward/bvm/commit/cc8e87c04aa26dc2faf9ad6f2f42be3143d77c11) | `plots_ar_nc0n1` |
| [CT06_DC_S0_M04](CT06_DC_S0_M04.json) | -4 | 524.27 | 520.73 | -3.54 | `20261224_182720_QimnKn` | [165c414d](https://github.com/WHHoward/bvm/commit/165c414dad067a47e30488415b4839a200f7e444) | `plots_pk4hr3z4` |
| [CT06_DC_S0_M02](CT06_DC_S0_M02.json) | -2 | 524.40 | 522.72 | -1.68 | `20261224_182801_XB13MG` | [88ece995](https://github.com/WHHoward/bvm/commit/88ece995381ba96c00a09b7a27b508fd44048592) | `plots_u3rti3s6` |
| [CT06_DC_S0_M01](CT06_DC_S0_M01.json) | -1 | 524.56 | 523.71 | -0.85 | `20261224_182843_UrREdT` | [cfc07fd0](https://github.com/WHHoward/bvm/commit/cfc07fd0017a99ecb47a13a507ada71b579931a5) | `plots_qtv9iztg` |
| [CT05_DC_S0_Z00](../CT_V1_20261224/CT05_DC_S0_Z00.json) | 0 | 524.68 | 524.68 | 0.00 | `20261224_180920_Z7XhOx` | [cdb2616b](https://github.com/WHHoward/bvm/commit/cdb2616b9cd50cabc8d195b2bf7343ae8f836c89) | `plots_j1iwt1o4` |
| [CT06_DC_S0_P01](CT06_DC_S0_P01.json) | 1 | 524.71 | 525.56 | 0.85 | `20261224_182925_E35mno` | [9ff67546](https://github.com/WHHoward/bvm/commit/9ff6754697f612f7a64a22923e8048cc181908e0) | `plots_pbi4rv3_` |
| [CT06_DC_S0_P02](CT06_DC_S0_P02.json) | 2 | 524.72 | 526.40 | 1.68 | `20261224_183004_MH7gzE` | [f4b0160c](https://github.com/WHHoward/bvm/commit/f4b0160c256bec440402fafc289e2fb46f6fb5bf) | `plots_h4ylrs7x` |
| [CT06_DC_S0_P04](CT06_DC_S0_P04.json) | 4 | 524.73 | 528.27 | 3.54 | `20261224_183045_vTdo3c` | [9c610d55](https://github.com/WHHoward/bvm/commit/9c610d552af235fc42f4148fca8484e6ce027d1c) | `plots_f63widlj` |
| [CT06_DC_S0_P08](CT06_DC_S0_P08.json) | 8 | 524.73 | 532.90 | 8.17 | `20261224_183126_sUA6b4` | [85bed783](https://github.com/WHHoward/bvm/commit/85bed78331284afe750cafb94e87ff351e17077d) | `plots_mvgcdsc0` |
| [CT05_DC_S0_P20](../CT_V1_20261224/CT05_DC_S0_P20.json) | 20 | 524.73 | 544.74 | 20.01 | `20261224_181003_NKm4ML` | [134cd354](https://github.com/WHHoward/bvm/commit/134cd354f40495b6c25478c3116fde2566826428) | `plots_ws5745a8` |

### S1 · 初态 1（ps）

| 工况与诊断 | 目标 Δ | Data 峰 | Carry 峰 | 实测 Δ | 运行 ID | 输入提交 | 图组 |
|---|---:|---:|---:|---:|---|---|---|
| [CT05_DC_S1_M20](../CT_V1_20261224/CT05_DC_S1_M20.json) | -20 | 524.73 | 504.75 | -19.98 | `20261224_181044_yznoeJ` | [33591c5c](https://github.com/WHHoward/bvm/commit/33591c5cff14bc75da14b1bb7817ec69f65fc34b) | `plots_c2meayod` |
| [CT06_DC_S1_M08](CT06_DC_S1_M08.json) | -8 | 524.81 | 516.74 | -8.07 | `20261224_183209_eCDHna` | [85c58715](https://github.com/WHHoward/bvm/commit/85c587159633f567f76c374fa1a0e1639f2e58cb) | `plots_k3_175b6` |
| [CT06_DC_S1_M04](CT06_DC_S1_M04.json) | -4 | 524.30 | 520.74 | -3.56 | `20261224_183252_IhAwt7` | [98f7f90a](https://github.com/WHHoward/bvm/commit/98f7f90a8914f7354afe58dffeca3948297b07b0) | `plots_nqz4z34e` |
| [CT06_DC_S1_M02](CT06_DC_S1_M02.json) | -2 | 524.42 | 522.74 | -1.68 | `20261224_183334_xmCH2o` | [0d41ca92](https://github.com/WHHoward/bvm/commit/0d41ca925391098623ad548bfa97bdc2d25a5719) | `plots_1yzotqdj` |
| [CT06_DC_S1_M01](CT06_DC_S1_M01.json) | -1 | 524.58 | 523.73 | -0.85 | `20261224_183416_0pPsMi` | [9ef0a4b9](https://github.com/WHHoward/bvm/commit/9ef0a4b927f8bbedce8fd9c5be3ecf3039eb0875) | `plots_n98nk2xw` |
| [CT05_DC_S1_Z00](../CT_V1_20261224/CT05_DC_S1_Z00.json) | 0 | 524.70 | 524.70 | 0.00 | `20261224_181124_cxTgG6` | [65bf7a66](https://github.com/WHHoward/bvm/commit/65bf7a66c3950ff29ae25ddec08f61afbd519c80) | `plots_qe74dibm` |
| [CT06_DC_S1_P01](CT06_DC_S1_P01.json) | 1 | 524.73 | 525.58 | 0.85 | `20261224_183456_7YzqMj` | [3cd72876](https://github.com/WHHoward/bvm/commit/3cd72876baeeff345f260a2eced2c570aebf826a) | `plots_zzkc3kyz` |
| [CT06_DC_S1_P02](CT06_DC_S1_P02.json) | 2 | 524.74 | 526.42 | 1.68 | `20261224_183537_HTBYo4` | [03fbc331](https://github.com/WHHoward/bvm/commit/03fbc33193266c27722777f0b635dff718f92a85) | `plots_276zahlc` |
| [CT06_DC_S1_P04](CT06_DC_S1_P04.json) | 4 | 524.74 | 528.30 | 3.56 | `20261224_183617_ba4oKo` | [f4165fae](https://github.com/WHHoward/bvm/commit/f4165faeecc6ab1d3a15fb9ffec602f147e865b8) | `plots_tt4r4_42` |
| [CT06_DC_S1_P08](CT06_DC_S1_P08.json) | 8 | 524.74 | 532.81 | 8.07 | `20261224_183658_X9Gzdx` | [10305e57](https://github.com/WHHoward/bvm/commit/10305e5722ae8298c0fb4e29d4c21a3497b554d4) | `plots_7k3p4zmr` |
| [CT05_DC_S1_P20](../CT_V1_20261224/CT05_DC_S1_P20.json) | 20 | 524.75 | 544.73 | 19.98 | `20261224_181206_eYDyYC` | [fb43867a](https://github.com/WHHoward/bvm/commit/fb43867af49c4d36dd0756053da3a914a1a1e455) | `plots__rwxy32v` |

## 实验边界

- 电路沿用 CT-V1 的 134 JJ、184 路信号、原终端与 READ 通路。CT06 均独立冷启动，步长 0.01 ps、终点 1000 ps。
  仅设置初态和 Carry 激励源时刻。相同初态的 Data、Carry 单路校准延迟差为零，未作事后调时。
- CT05 锚点引用 [原索引](https://github.com/WHHoward/bvm/tree/66af823aa172a3ee331807c60b4f35ec4e3fa729/research/run-index/CT_V1_20261224) 和原运行摘要，不重算电路。原有 CT03 及 CT04 记录保持不变。
- S1 在 200 ps 由 Data 预置。预置窗 [180,400)，初态窗 [400,460)，COUNT 窗 [460,650)，稳态窗 [720,780)，READ 窗 [800,930)，最终窗 [940,990)。
  Data 在 500 ps 触发，Carry 在 500 + 目标 Δ 触发，READ 在 800 ps 触发。理论 COUNT 后 B1 为初态、B2 为 1，Carry 为 1，SUM 为初态，READ 后 B1 为 0。CSV 中仅在 expected 字段登记这些理论值。
- 每个新工况保留 `res.html`、`res_collision.html`、`res_junction.html`。后两页默认 500–580 ps，横轴自动缩放可查看 [450,650) 的全部 20,000 个原始采样点。不同工况按同页、同单位共用显示范围下限，超限自动扩展，不裁剪数据。

## 测量口径

- 正式 COUNT 窗内，Data 取 `V(LB_LINK_3_C1)`，Carry 取 `V(LB_TS_CARRY_B1)`，均为节点对地正向电压。连续 ≥0.30 mV 样点形成活动段，段内原始最大值的首个样点为候选峰。保留全部候选，CSV 多值用竖线分隔，JSON 另含幅度。
- 两端均为唯一候选且平台检查无标记时，实测 Δ 取 Carry 峰时刻减 Data 峰时刻，保留到 0.01 ps。无法可靠配对记为 UNKNOWN。零时差只表示原始网格上的同刻峰。
- [输入路径取证](../../../tools/bvm_v2/ct_measure.py) 沿用 CT05 判据。初态取整个检查窗的 T1.L9，空、满中心 20.274、191.4931 µA，各取间距的 1/3 为半宽。驱动链端点与方向见各用例 PROBE_MAP.csv。逐结独立展开 rad，以同方向、同窗实际时间列的梯形积分除以 2.067833848×10⁻¹⁵ Wb，与相位增量除以 2π 对照。跨带时刻为相对于窗首的半整数圈带变化发生后的首个原始样点。增量、积分和活动段都不单独解释为 SFQ 数量。
- 诊断 JSON 保留预置与正式输入的源、驱动和末级节点、同结相位与面积。三个 CB 的 L1～L4、B1 全部 11 结、B1/B2 存储与下游波形保留在 raw.csv，未在此进行功能分类。

在服务器 active 执行 `../python/bin/python3 -I -B tools/bvm_v2/ct_v2_index.py <新输出目录>` 可只读复算索引及新工况诊断。脚本拒绝覆盖已有目录，不调用求解器。
