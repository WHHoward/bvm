# CT-V1 · B1 汇接平台与双路激励

[统一索引](INDEX.csv) 共 14 行，11 组已运行。CT03_D2_S0_T20 保留原 REVIEW 标记，
CT03_D2_S1_T20 和 CT04 两组维持 NOT_RUN。本次仅执行六组 CT05，每组独立冷启动一次。
[首批索引](https://github.com/WHHoward/bvm/blob/b0d7bc85f44fc3e2c64d3f60146ce1ff30bc7a9f/research/run-index/CT_V1_20261224/INDEX.csv) 与当前索引的前八条数据完全相同。

## CT05 · 双路峰时刻（ps）

| 工况 | Run ID | 目标 Δ | Data 峰 | Carry 峰 | 实测 Δ | 诊断 | 图组 |
|---|---|---:|---:|---:|---:|---|---|
| [CT05_DC_S0_M20](CT05_DC_S0_M20.json) | `20261224_180837_0zeNcY` | -20 | 524.74 | 504.73 | -20.01 | CONSISTENT | `plots_kx811r2w` |
| [CT05_DC_S0_Z00](CT05_DC_S0_Z00.json) | `20261224_180920_Z7XhOx` | 0 | 524.68 | 524.68 | +0.00 | CONSISTENT | `plots_j1iwt1o4` |
| [CT05_DC_S0_P20](CT05_DC_S0_P20.json) | `20261224_181003_NKm4ML` | 20 | 524.73 | 544.74 | +20.01 | CONSISTENT | `plots_ws5745a8` |
| [CT05_DC_S1_M20](CT05_DC_S1_M20.json) | `20261224_181044_yznoeJ` | -20 | 524.73 | 504.75 | -19.98 | CONSISTENT | `plots_c2meayod` |
| [CT05_DC_S1_Z00](CT05_DC_S1_Z00.json) | `20261224_181124_cxTgG6` | 0 | 524.7 | 524.7 | +0.00 | CONSISTENT | `plots_qe74dibm` |
| [CT05_DC_S1_P20](CT05_DC_S1_P20.json) | `20261224_181206_eYDyYC` | 20 | 524.75 | 544.73 | +19.98 | CONSISTENT | `plots__rwxy32v` |

Data 在 500 ps 触发，Carry 在 480、500 或 520 ps 触发。S1 另有 200 ps Data 预置，READ 在 800 ps 触发。
同初态单脉冲锚点的相对延迟差均为零。理论 COUNT 后 B1 等于初态，B2 为 1，Carry 数为 1，
SUM 数等于初态，READ 后 B1 为 0。这些是理论标签，physical_review=PENDING。

仅在 [460,650) ps 选取两个实际 CB 端口各自的原始正峰，逐级诊断一致且每端只有一个候选峰时，
以 Carry 时间减 Data 时间。空白表示未可靠配对。时间分辨率为 0.01 ps，0.00 表示同一个采样时刻。
JSON 中的 launch.D_test、launch.C_test 保留源峰、逐级区段、带符号面积、驱动链同结相位与积分。
三个 CB 和 T1 的支路电流、结活动及输出接收过程留在服务器 raw.csv，未作计数或机制判读。

生成新目录的只读复算命令为
`../python/bin/python3 -I -B tools/bvm_v2/ct_index.py <新目录> --ct05`。
此模式保留统一索引前八行，仅重新读取六组 CT05，生成完整 CSV 和六份诊断 JSON。

## 范围与连接

源为 TS07_LONG10_CARRY_DELAY1 / 20261224_162750_x4J2CW，输入提交
4e93c81f699a8b48e7bd71ed934ef32e9df88a45。独立冷启动，0.01 ps，1000 ps。
[生成器](../../../tools/bvm_v2/ct_v1.py) 读取冻结网表及 8 个文件，逐一核对源摘要。
每次相同的 134 JJ 网表包含 2 个 T1、6 个 CB、10 个 sJTL、19 个 jtl2、
2 个 D²FF、2 个 DFF、6 个 dcsfq2。被测 XLB_T1_B1 本体为 11 JJ。
两个匹配的 2 Ω → dcsfq2 → jtl2 → sJTL 发生通路分别驱动原 Data 和 Carry CB。
Shift 侧保留 B0 D²FF、原 jtl2 和 CB，控制保持静默。B1 SUM 仍接原 jtl2 和
D²FF。B1 Carry 保留六级 sJTL、CB 和 B2 T1，READ 保留实际接收链。
外围静默输入和远端输出切口及 12 Ω 处理逐项列于各用例 PREFLIGHT.md，不能外推成整块电气等效。

## 导航与判据

桌面 BVM 实验图集按运行 ID 打开。res.html 覆盖全程，res_collision.html 与
res_junction.html 为 [450,650) ps 原始逐点波形，后者包括三个 CB、目标 T1 共
17 个结的配对电压与相位。驱动中间节点、接收器和其余支路保留在 raw.csv。
Bridge 根为 lab.bvm.runs，路径见索引。所有时间使用 ps，Bridge 原始时间使用 s。

- 单脉冲 CT01/02 兼作相同初态的延迟锚点，无额外调试仿真。S1 在 200 ps
  通过 Data 预置，预置与正式激励分别在 [180,400)、[460,650) ps 取证。
  [400,460) ps 全窗检查 L9，中心为 20.274、191.4931 µA，半宽取中心距的
  1/3。B2、D²FF、Result 初态采用已登记的 A4 各自电流带，Shift、CLK、输出和
  控制等静默参考取绝对最大电压，见 JSON 中 initial_uA、quiet_absmax_mV。
- 源时刻取 PWL 上升起点。正峰取连续 ≥0.30 mV 区域的原始最大样点，同值取首点。
  Data 和 Carry 实际输入分别是 V(LB_LINK_3_C1)、V(LB_TS_CARRY_B1)，末级 sJTL
  与 CB 的共用节点。双路取 Carry 减 Data，同路取第二个减第一个。缺少两个可配对
  标记时不填间隔。实测单脉冲延迟两路均为 S0 24.73 ps、S1 24.75 ps，匹配差为零。
- 各级保留带符号的实际时间梯形积分，Φ₀ = 2.067833848e−15 Wb。逐结独立展开原始
  rad，相同测量方向和窗口下比较 Δφ/(2π) 与 ∫Vdt/Φ₀，容差及方向见预检和探针表。
  以直流转换器输出结、两级 JTL 结、末级 sJTL 结的相位跨带顺序交叉检查链路。
  初版诊断误把中间 jtl2 节点的越阈段数作为触发数检查。单触发呈现双峰，已保留
  全部标记并改为核对相位顺序与段内活动，未更改 CB 端门限或重新求解。
  CONSISTENT 仅表示驱动与初态证据相容，不能据此认证 SFQ 事件数或下游逻辑。
- CT03_D2_S0_T20 在 500、520 ps 有两个源触发，实测 V(CT_D) 峰在 501、521 ps。
  V(CT_D_DRV) 仅有 519.94 ps 一个候选正峰，Data CB 输入仅有 524.73 ps 一个。
  B03|XCT_DC_D 净相位约 0.999995 圈、同结积分约 0.999995 Φ₀，末级 BJ1
  相应约 0.999740 圈和 0.999740 Φ₀。未建立 20 ps 双输入，不能用于评价 CB-T1
  的双脉冲接收能力。未分析计数末态、Carry 数、SUM 数、机理或安全工作窗口。

## 首批五组只读复算

在服务器 active 使用 V2 Python 调用
`../python/bin/python3 -I -B tools/bvm_v2/ct_index.py <新建的输出目录> 5`。
该脚本只读已登记数据，拒绝覆盖旧输出，不调用求解器。
