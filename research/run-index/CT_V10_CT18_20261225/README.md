# CT-V10 · CT18 三路独立 PWL-CB-T1

[全部运行及实测字段](INDEX.csv) · [四个平台对照](COMPARISON.csv) · [输入链](INPUTS.csv) · [逐结证据](JUNCTIONS.csv) · [电流同刻记录](CURRENTS.csv)

基准为 [CT17 双路最小平台](https://github.com/WHHoward/bvm/tree/3767f2c412a90f3c5617a1392735c20251ec0ee7/test/exploration/bvm-sfq-cim/manual/cb_t1_collision_v1/CT17_DUAL_PWL_CB_MINIMAL_D2_S0_T0000FS)，运行 20261225_005637_CavKs4。原有 7 个实例、5 份模型、3 个 12 Ω 对地端口、3 个 T1 偏置与 D/C 驱动链保持原样。新增 X 是 D 支路按节点一一重命名的独立副本。三套 jtl2、sJTL、CB 加一个 T1，展开 6 + 3 + 6 + 11 = 26 JJ。共 148 路探针，含时间列共 149 列。

每次独立冷启动。S1 在 80 ps 由 D 预置。每条正式输入最多一次 1.033916924 mV、1/1/1 ps 脉冲。X 静默时独立电压源全程为零，偏置和器件保留。无读出及复位，未改时序模拟器。科学审查均为 `physical_review=PENDING`。

## 逐例导航

下表时间为 ps，工况后缀中的数字偏移为 fs。点击工况可查看紧凑取证 JSON，输入列链接到冻结提交。D/C/X 是三个实际 CB 输入的主要电压峰，J1+、J11+ 是对应 T1 结的正向半整数跨带次数，X2− 是第三路 CB.BJ2 的负向跨带次数。这些标记不能单独等同于有效 SFQ 数。末态取整个稳态窗。标记列表示需要对照的字段，不能用作电路验收。

| 工况 | Run ID | 输入 | D | C | X | 初→末 | J1+ | J11+ | X2− | 标记 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [D1_S0](CT18_TRIPLE_PWL_CB_D1_S0.json) | 20261225_180932_tMEmgU | [2540b457](https://github.com/WHHoward/bvm/commit/2540b457fc3269794118f02c8e7a9c87245b4142) | 187.35 | N/A | N/A | 0→1 | 1 | 0 | 1 | — |
| [D1_S1](CT18_TRIPLE_PWL_CB_D1_S1.json) | 20261225_181002_cbVjx2 | [833876ef](https://github.com/WHHoward/bvm/commit/833876ef417c12533afe3c3a3158da56b90fd183) | 187.36 | N/A | N/A | 1→0 | 1 | 1 | 1 | — |
| [C1_S0](CT18_TRIPLE_PWL_CB_C1_S0.json) | 20261225_181031_ZW0t3h | [78469aa1](https://github.com/WHHoward/bvm/commit/78469aa14eb87fda229bb02ef6e2e23c1b1d927f) | N/A | 187.35 | N/A | 0→1 | 1 | 0 | 1 | — |
| [C1_S1](CT18_TRIPLE_PWL_CB_C1_S1.json) | 20261225_181101_nJhAdr | [f9a66901](https://github.com/WHHoward/bvm/commit/f9a66901261b1b1af16d72918511e30e78e2bf5d) | N/A | 187.36 | N/A | 1→0 | 1 | 1 | 1 | — |
| [X1_S0](CT18_TRIPLE_PWL_CB_X1_S0.json) | 20261225_181130_Yr286s | [2c4aecc0](https://github.com/WHHoward/bvm/commit/2c4aecc048c641ec7f6f6b50e698372792bb5a88) | N/A | N/A | 187.35 | 0→1 | 1 | 0 | 0 | — |
| [X1_S1](CT18_TRIPLE_PWL_CB_X1_S1.json) | 20261225_181159_WJuCxu | [49ba5464](https://github.com/WHHoward/bvm/commit/49ba54644dbea9f3df261f2e4710738cc921dc82) | N/A | N/A | 187.36 | 1→0 | 1 | 1 | 0 | — |
| [D2_S0_T0000FS](CT18_TRIPLE_PWL_CB_D2_S0_T0000FS.json) | 20261225_181228_Ct6FT8 | [a0a1abeb](https://github.com/WHHoward/bvm/commit/a0a1abeb4e58951618932a80d0ea13acfc0ae219) | 187.3 | 187.3 | N/A | 0→0 | 2 | 1 | 2 | — |
| [D2_S0_T2500FS](CT18_TRIPLE_PWL_CB_D2_S0_T2500FS.json) | 20261225_181258_OPiBAY | [5650ef3e](https://github.com/WHHoward/bvm/commit/5650ef3eed35a45eb3faf993731b36c7c0b965bf) | 187.34 | 189.47 | N/A | 0→1 | 1 | 0 | 1 | 复核 |
| [D2_S0_T4000FS](CT18_TRIPLE_PWL_CB_D2_S0_T4000FS.json) | 20261225_181327_1WnMZh | [2d22cb35](https://github.com/WHHoward/bvm/commit/2d22cb354ff701880adc0f661e91e6301f53700b) | 187.35 | 190.9 | N/A | 0→1 | 1 | 0 | 1 | 复核 |
| [D2_S0_T4250FS](CT18_TRIPLE_PWL_CB_D2_S0_T4250FS.json) | 20261225_181356_nEjBCu | [73851c98](https://github.com/WHHoward/bvm/commit/73851c98382bd213772ce1e90c5f929c168a9d2f) | 187.35 | 191.15 | N/A | 0→1 | 1 | 0 | 1 | 复核 |
| [D2_S0_T6000FS](CT18_TRIPLE_PWL_CB_D2_S0_T6000FS.json) | 20261225_181426_uPzIAD | [56021c52](https://github.com/WHHoward/bvm/commit/56021c52e725395d1ac1fdd54a1f0cd00e392c13) | 187.35 | 193.04 | N/A | 0→0 | 2 | 1 | 2 | — |
| [D2_S0_T20000FS](CT18_TRIPLE_PWL_CB_D2_S0_T20000FS.json) | 20261225_181455_tNXq4g | [90c331cc](https://github.com/WHHoward/bvm/commit/90c331ccfd34ee68fa8ae563bad85f9f0d28a380) | 187.35 | 207.36 | N/A | 0→0 | 2 | 1 | 2 | — |
| [D2_S1_T0000FS](CT18_TRIPLE_PWL_CB_D2_S1_T0000FS.json) | 20261225_181524_auPEGd | [a591e509](https://github.com/WHHoward/bvm/commit/a591e5094365d0a949a1dcaa760adb6c7b320a07) | 187.31 | 187.31 | N/A | 1→0 | 1 | 1 | 1 | 复核 |
| [D2_S1_T2500FS](CT18_TRIPLE_PWL_CB_D2_S1_T2500FS.json) | 20261225_181554_HMUknP | [579fd6d5](https://github.com/WHHoward/bvm/commit/579fd6d56c492d7597bdfd097018418c0c7ec186) | 187.36 | 189.48 | N/A | 1→0 | 1 | 1 | 1 | 复核 |
| [D2_S1_T4000FS](CT18_TRIPLE_PWL_CB_D2_S1_T4000FS.json) | 20261225_181623_J8nIBh | [08bf8082](https://github.com/WHHoward/bvm/commit/08bf8082926f8d35d97278fd55374045e30f42a9) | 187.36 | 190.93 | N/A | 1→0 | 1 | 1 | 1 | 复核 |
| [D2_S1_T4250FS](CT18_TRIPLE_PWL_CB_D2_S1_T4250FS.json) | 20261225_181652_nxc6mU | [74b08ad3](https://github.com/WHHoward/bvm/commit/74b08ad37c8b54dd99660d92b343dd2f6e100c84) | 187.36 | 191.18 | N/A | 1→0 | 1 | 1 | 1 | 复核 |
| [D2_S1_T6000FS](CT18_TRIPLE_PWL_CB_D2_S1_T6000FS.json) | 20261225_181721_JdJPgf | [d4523291](https://github.com/WHHoward/bvm/commit/d452329158ded9d13742b8b646a6ae98ae9a2e5a) | 187.36 | 193.13 | N/A | 1→1 | 2 | 1 | 2 | — |
| [D2_S1_T20000FS](CT18_TRIPLE_PWL_CB_D2_S1_T20000FS.json) | 20261225_181751_jLU8V3 | [9bf3add4](https://github.com/WHHoward/bvm/commit/9bf3add4a0f8b9f56e034c41e22a9b425c8e54fa) | 187.36 | 207.35 | N/A | 1→1 | 2 | 1 | 2 | — |
| [D3_S0_C0_X0FS](CT18_TRIPLE_PWL_CB_D3_S0_C0_X0FS.json) | 20261225_181820_Az8DZL | [dab96086](https://github.com/WHHoward/bvm/commit/dab96086cdaadd63663e161adcc8fa69a1095f72) | 187.25 | 187.25 | 187.25 | 0→1 | 1 | 0 | 0 | 复核 |
| [D3_S0_C0_X6000FS](CT18_TRIPLE_PWL_CB_D3_S0_C0_X6000FS.json) | 20261225_181849_Uv25yv | [60bae572](https://github.com/WHHoward/bvm/commit/60bae572693c64381f85d2573ff31394374bc237) | 187.3 | 187.3 | 193.47 | 0→0 | 2 | 1 | 1 | 复核 |
| [D3_S0_C0_X20000FS](CT18_TRIPLE_PWL_CB_D3_S0_C0_X20000FS.json) | 20261225_181919_keT5MQ | [a2c984c5](https://github.com/WHHoward/bvm/commit/a2c984c50eefbeb68276eb8a65603af4de29d159) | 187.3 | 187.3 | 207.4 | 0→1 | 3 | 1 | 2 | — |
| [D3_S0_C4250_X8500FS](CT18_TRIPLE_PWL_CB_D3_S0_C4250_X8500FS.json) | 20261225_181948_z6noAu | [4a3c802e](https://github.com/WHHoward/bvm/commit/4a3c802e762c156d8921550cee55a73129c367e3) | 187.35 | 191.15 | 196.07 | 0→0 | 2 | 1 | 1 | 复核 |
| [D3_S0_C6000_X12000FS](CT18_TRIPLE_PWL_CB_D3_S0_C6000_X12000FS.json) | 20261225_182017_T2VpYU | [40221cd4](https://github.com/WHHoward/bvm/commit/40221cd4c9ecae64568acfaeca35923477a93fe5) | 187.35 | 193.04 | 199.47 | 0→1 | 3 | 1 | 2 | — |
| [D3_S0_C20000_X40000FS](CT18_TRIPLE_PWL_CB_D3_S0_C20000_X40000FS.json) | 20261225_182046_Kmolf3 | [dd9919cd](https://github.com/WHHoward/bvm/commit/dd9919cdf5dd5d1e15eaf8cf6cdf470c4dfc3313) | 187.35 | 207.36 | 227.35 | 0→1 | 3 | 1 | 2 | — |
| [D3_S1_C0_X0FS](CT18_TRIPLE_PWL_CB_D3_S1_C0_X0FS.json) | 20261225_182115_tm1qRd | [452a1ba2](https://github.com/WHHoward/bvm/commit/452a1ba20ab960c91574e990af7ce5c652769272) | 187.27 | 187.27 | 187.27 | 1→0 | 1 | 1 | 0 | 复核 |
| [D3_S1_C0_X6000FS](CT18_TRIPLE_PWL_CB_D3_S1_C0_X6000FS.json) | 20261225_182146_v52n1W | [29d0e585](https://github.com/WHHoward/bvm/commit/29d0e585bc504ccb9973095ee2151c7329fbbea7) | 187.31 | 187.31 | 193.48 | 1→1 | 2 | 1 | 1 | 复核 |
| [D3_S1_C0_X20000FS](CT18_TRIPLE_PWL_CB_D3_S1_C0_X20000FS.json) | 20261225_182216_349iPP | [43eae78e](https://github.com/WHHoward/bvm/commit/43eae78e9a237c0e364d17fa67d8751434814d77) | 187.31 | 187.31 | 207.35 | 1→1 | 2 | 1 | 1 | 复核 |
| [D3_S1_C4250_X8500FS](CT18_TRIPLE_PWL_CB_D3_S1_C4250_X8500FS.json) | 20261225_182245_l7EkQn | [26b80b23](https://github.com/WHHoward/bvm/commit/26b80b234f870dae53acd36fc7cad1dd37811871) | 187.36 | 191.18 | 196.04 | 1→1 | 2 | 1 | 1 | 复核 |
| [D3_S1_C6000_X12000FS](CT18_TRIPLE_PWL_CB_D3_S1_C6000_X12000FS.json) | 20261225_182314_mF4ywh | [6e21655f](https://github.com/WHHoward/bvm/commit/6e21655f9cc30e9c8b545823cd1134ce384c3043) | 187.36 | 193.13 | 199.22 | 1→1 | 4 | 2 | 3 | 复核 |
| [D3_S1_C20000_X40000FS](CT18_TRIPLE_PWL_CB_D3_S1_C20000_X40000FS.json) | 20261225_182343_ILUzap | [a4e8909d](https://github.com/WHHoward/bvm/commit/a4e8909de8b3879daa72a098c6e8d8be60e0ae88) | 187.36 | 207.35 | 227.36 | 1→0 | 3 | 2 | 2 | — |

## 证据口径

- 所有时间窗左闭右开。偏置 [50,75)，预置活动 [75,150)，初态 [150,165)，COUNT [165,300)，正式积分与相位 [165,330)，末态 [300,340)，尾窗 [340,350)。S1 的预置不计入正式测量。原始 0.01 ps 网格保留已登记的 0.17 至 0.19 ps 间隔，不插值重采样。电压与电流按原网表方向，时间积分用实际秒列和带符号梯形法，Φ₀ = 2.067833848 × 10⁻¹⁵ Wb。
- D、C、X 主峰按 CT17 的 0.30 mV 候选极大值、半高区间与歧义筛查方法选取，并检查本支路末级 sJTL 的相位及面积。C−D、X−D、X−C 由独立主峰计算。无法唯一配对记 UNKNOWN。未触发支路的到达时间记 N/A，所有分支保留活动段、候选峰及积分。静默 X 的 BJ2 和 L4 独立记录。
- 每个 JJ 独立展开原始 rad，以对应前置稳定窗的相位中位数为基准。记录 floor((φ−φ基准)/(2π)+0.5) 变化后的首个原始时刻及方向，净圈数按同窗首末点相位差计算。JUNCTIONS 同时给出同结积分及残差。L9 参考中心为 20.274 和 191.4931 µA，半宽为中心距的三分之一，整窗在带内时登记状态。完整 band_trace 见逐例 JSON。
- KCL 残差为 D.L4 + C.L4 + X.L4 − T1.L1，单位 µA。CURRENTS 包含三个 CB 与 J1、J11 跨带、L9 换带和 L4 极值处的同刻电流。INDEX 给出全程与正式窗最大绝对值、RMS、Carry 端口电压积分和终端 12I 的独立积分。
- 最后时刻分列保存。last_J1_L9_marker_ps 取末次正向 J1 跨带与 L9 最后入带并保持至尾窗的较晚时刻。last_J11_port_marker_ps 取末次正向 J11 与末次 Carry 端口绝对电压达到 0.30 mV 后首个低于门限样点的较晚时刻。completion_proxy 另要求初态、驱动、相关结相位与电压面积、末态或端口证据相符。不齐全记 UNKNOWN，无预期且无观察到的 Carry 记 N/A。上述时间仅用于定位，不能当作恢复时间或安全输入间隔。
- 稳定性筛查沿用 300 ps 后非偏置电压活动绝对值 0.30 mV 门限，并比较末态和尾窗判带。补充检查三路 L4 与 T1.L1、L9 尾窗峰峰值小于 1 µA。该补充门限是工程筛查选择。记录全部末段活动，不延长仿真。所有比较保留未筛选数据，标记不会触发重算。

## 对照边界

COMPARISON 按 compare_to 连接当前运行。TARGET 为 CT18。SAME_SOURCE 表示相同初态和 D/C 触发，SAME_DC_X_ADDED 表示在同一 D/C 上增加 X 激励。4.25 ps 没有同点历史数据，列出 4 和 6 ps 邻近工况并标 NEIGHBOR_ONLY。仅触发 X 时不存在同源历史工况。CT15 为完整外围负载，第三路由原静默 Shift 电路驱动。CT16 移除 B1 Shift 后仍保留接收负载。CT17 和 CT18 使用三个被动端口终端。X 支路与原 Shift 的驱动、负载边界不同，不能由时序相近推出电气等效或因果关系。

## 访问与复算

桌面「BVM 实验图集」按 CT18_TRIPLE_PWL_CB 和 Run ID 查看。res.html 保留 [0,350)，res_collision.html 与 res_junction.html 保留 [165,350)，全部 stacked，每行一轨。Research Bridge 根为 lab.bvm.runs，使用 INDEX.csv 的 bridge_path 查询 raw。运行目录和图组在 gallery_directory 中列出。

[输入生成](../../../tools/bvm_v2/ct_v10.py) · [只读测量](../../../tools/bvm_v2/ct_v10_measure.py) · [统一索引](../../../tools/bvm_v2/ct_v10_index.py)

在有权读取相应登记的 lab active 工作树，可用项目 Python 运行 `python3 -I -B tools/bvm_v2/ct_v10_index.py <全新目录>` 从已保存波形复算数据表。历史 CT15～CT17 只读引用已匹配的登记与取证记录。没有新增对照求解。
