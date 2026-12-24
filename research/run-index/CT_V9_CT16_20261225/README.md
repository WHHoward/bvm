# CT16 · 移除 B1 静默 Shift 支路

92 JJ，190 路信号。见[三平台统一对照及方法](../CT_V9_20261225/)。每行的工况链接指向独立证据，输入列链接到冻结提交。ΔCB 和 ΔT1 单位均为 ps。B1、B2 为 [300,340) ps 整窗电流带记录。物理审查均为 PENDING。

| 工况 | Run ID | 输入 | ΔCB | ΔT1 | B1 | B2 | QA |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [D1_S0](CT16_DUAL_PWL_CB_NOSHIFT_D1_S0.json) | 20261225_005043_pyXHZm | [6b7a7753b](https://github.com/WHHoward/bvm/commit/6b7a7753b31e8af9129e804ae3d0da7d8f3d0bf7) | N/A | N/A | 1 | 0 | PASS |
| [D1_S1](CT16_DUAL_PWL_CB_NOSHIFT_D1_S1.json) | 20261225_005124_VwmAfQ | [aed88853c](https://github.com/WHHoward/bvm/commit/aed88853c32f7dcffb949692372ef2b0f17a70bf) | N/A | N/A | 0 | 1 | PASS |
| [C1_S0](CT16_DUAL_PWL_CB_NOSHIFT_C1_S0.json) | 20261225_005200_yd6hFU | [f44cec7be](https://github.com/WHHoward/bvm/commit/f44cec7beea025bf512fd2aabe36ec59098d6046) | N/A | N/A | 1 | 0 | PASS |
| [C1_S1](CT16_DUAL_PWL_CB_NOSHIFT_C1_S1.json) | 20261225_005236_6nyuy0 | [b32c20fd2](https://github.com/WHHoward/bvm/commit/b32c20fd247767dda392c4eb57b91268552ba296) | N/A | N/A | 0 | 1 | PASS |
| [D2_S0_T0000FS](CT16_DUAL_PWL_CB_NOSHIFT_D2_S0_T0000FS.json) | 20261225_005601_Fjk03r | [2651c6c51](https://github.com/WHHoward/bvm/commit/2651c6c5145eb77f847a0371f90e44cb0f1f0684) | 0.0 | UNKNOWN | 1 | 0 | PASS |
| [D2_S0_T2000FS](CT16_DUAL_PWL_CB_NOSHIFT_D2_S0_T2000FS.json) | 20261225_005710_ZMFVyq | [f457914e2](https://github.com/WHHoward/bvm/commit/f457914e2e732409e714095967e8014aa304c2d7) | 1.63 | UNKNOWN | 1 | 0 | PASS |
| [D2_S0_T2500FS](CT16_DUAL_PWL_CB_NOSHIFT_D2_S0_T2500FS.json) | 20261225_005819_aq28WC | [205d651ea](https://github.com/WHHoward/bvm/commit/205d651eae6e32fce06a7bb228ed1bef8a5e2de2) | 2.07 | UNKNOWN | 1 | 0 | PASS |
| [D2_S0_T4000FS](CT16_DUAL_PWL_CB_NOSHIFT_D2_S0_T4000FS.json) | 20261225_005926_za1YzL | [314037472](https://github.com/WHHoward/bvm/commit/314037472497558c6d5c2a644680f8edfc3e45a5) | 3.47 | UNKNOWN | 1 | 0 | PASS |
| [D2_S0_T6000FS](CT16_DUAL_PWL_CB_NOSHIFT_D2_S0_T6000FS.json) | 20261225_010035_BFFLvj | [e83bd7e63](https://github.com/WHHoward/bvm/commit/e83bd7e63cae6bc9d11ca0a13aebddf4df414f43) | 5.93 | 6.03 | 0 | 1 | PASS |
| [D2_S0_T20000FS](CT16_DUAL_PWL_CB_NOSHIFT_D2_S0_T20000FS.json) | 20261225_010142_3UqRT9 | [7cfd0d731](https://github.com/WHHoward/bvm/commit/7cfd0d731542353dcf2fd3e6e79f3a196adfbc26) | 20.02 | 20.72 | 0 | 1 | PASS |
| [D2_S1_T0000FS](CT16_DUAL_PWL_CB_NOSHIFT_D2_S1_T0000FS.json) | 20261225_010253_rx0s7G | [b98f3051f](https://github.com/WHHoward/bvm/commit/b98f3051f6abad29495ccc4a9c1aa79d12ad7358) | 0.0 | UNKNOWN | 0 | 1 | PASS |
| [D2_S1_T2000FS](CT16_DUAL_PWL_CB_NOSHIFT_D2_S1_T2000FS.json) | 20261225_010402_5CkFSE | [0a74e789e](https://github.com/WHHoward/bvm/commit/0a74e789e46f04db33993804b882614d89653729) | 1.62 | UNKNOWN | 0 | 1 | PASS |
| [D2_S1_T2500FS](CT16_DUAL_PWL_CB_NOSHIFT_D2_S1_T2500FS.json) | 20261225_010509_Lxyyht | [7e33d3ad6](https://github.com/WHHoward/bvm/commit/7e33d3ad6029d4c4fb2cb8b6350c7b7242b36a11) | 2.06 | UNKNOWN | 0 | 1 | PASS |
| [D2_S1_T4000FS](CT16_DUAL_PWL_CB_NOSHIFT_D2_S1_T4000FS.json) | 20261225_010617_hS848J | [fa50db38c](https://github.com/WHHoward/bvm/commit/fa50db38cb5fc636a9a7cc561ef4c2b01af6bc59) | 3.49 | UNKNOWN | 0 | 1 | PASS |
| [D2_S1_T6000FS](CT16_DUAL_PWL_CB_NOSHIFT_D2_S1_T6000FS.json) | 20261225_010724_XNjLcX | [c667c965a](https://github.com/WHHoward/bvm/commit/c667c965a620634887b92c6ddd7e18b86f780c30) | 5.92 | 6.28 | 1 | 1 | PASS |
| [D2_S1_T20000FS](CT16_DUAL_PWL_CB_NOSHIFT_D2_S1_T20000FS.json) | 20261225_010832_MYe0E4 | [e5b4b89b4](https://github.com/WHHoward/bvm/commit/e5b4b89b4047c6d0dcc72fa3f31c530e3e98dc9c) | 19.99 | 19.27 | 1 | 1 | PASS |

## 定位原始记录

[INDEX.csv](INDEX.csv) 包含完整输入提交、raw SHA-256、图组目录与 Bridge 路径。桌面「BVM 实验图集」中按 Case 和 Run ID 进入。res.html 覆盖 0–350 ps，res_collision.html 与 res_junction.html 默认显示 175–235 ps，保留 [165,300) ps 原始网格。共轴图分别显示两个 CB 输入电压。

## 数据表

- TOPOLOGY 记录实例和电气边界。STATIC 和 QUIET 给出静态窗口分布和节点电压绝对最大值。
- ORDER 按时间列出全部跨带方向，JUNCTIONS 按结列出相位、积分和残差。AFTER_FIRST 按第一次正向 B_J1 跨带至后续标记分别统计区间，重叠区间不应相加。
- MILESTONES 对齐 L9 进出带和 L4 换向，FLUX 在关键结跨带及固定时刻并列积分和电路方程。RESIDUALS 给出 KCL 与各路径误差。

[INDEX.csv](INDEX.csv) · [TOPOLOGY.json](TOPOLOGY.json) · [GATE.json](GATE.json) · [STATIC.csv](STATIC.csv) · [QUIET.csv](QUIET.csv) · [ORDER.csv](ORDER.csv) · [JUNCTIONS.csv](JUNCTIONS.csv) · [AFTER_FIRST.csv](AFTER_FIRST.csv) · [MILESTONES.csv](MILESTONES.csv) · [FLUX.csv](FLUX.csv) · [RESIDUALS.csv](RESIDUALS.csv)
