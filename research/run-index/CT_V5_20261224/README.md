# CT-V5 · 无主动输入 CB 对照

[36 组统一索引](INDEX.csv) · [单脉冲门槛记录](SINGLE_GATES.json) · [134 JJ 原平台历史引用](REFERENCES.csv)

- [STAGES.csv](STAGES.csv) 分开列出预置及正式输入的 PWL 正峰、DC/SFQ 三个结、jtl2 两个结、末级 sJTL、输出线圈极值及时间，包括未受激的支路。
- [CT09 静态表](CT09_STATIC.csv)、[CT10 静态表](CT10_STATIC.csv)、[CT11 静态表](CT11_STATIC.csv) 列出每个存储、偏置、输入与输出电流及各结原始相位的最小值、中位数和最大值。静默节点的绝对电压上限见每次诊断 JSON 的 state。
- [ACTIVITY.csv](ACTIVITY.csv) 列出逐结候选峰、带符号积分、相位增量及跨带方向和时间。每次 JSON 还保留各电压探针正负候选段、积分、支路电流极值和各窗状态带。
- [电路生成与预检](../../../tools/bvm_v2/ct_v5.py) · [只读测量](../../../tools/bvm_v2/ct_v5_measure.py) · [重建索引](../../../tools/bvm_v2/ct_v5_index.py)

在桌面「BVM 实验图集」按运行号搜索，或使用 INDEX 的 bridge_path 查询 lab.bvm.runs。每次运行独立冷启动。
res.html 覆盖 [0,350) ps，res_collision.html 与 res_junction.html 原样保留 [165,300) ps；
Collision 初始视口 170–280 ps。原始网格 0.01 ps，实际 raw 摘要与提交见索引。无 READ 的 SUM 读出及清零标为 N/A。

## 单脉冲与条件执行

| 拓扑 | JJ | 信号数 | 主动路径与独立支路时间参考 | 单脉冲门槛 | 双脉冲 |
|---|---:|---:|---|---|---|
| 参考 | 134 | 184 | 两个主动 CB 输入节点的电压正峰 | 引用既有记录 | 未重跑 |
| A · CT09 | 130 | 295 | 两路 DC/SFQ → jtl2 → sJTL，BJ1 与 L2 | HOLD | 8 组 NOT_RUN |
| B · CT10 | 124 | 249 | 两路 DC/SFQ 直接接入，B03 与 L6 | HOLD | 8 组 NOT_RUN |
| C · CT11 | 124 | 247 | 仅 Data DC/SFQ → jtl2 → sJTL，BJ1 与 L2 | PASS | 10 组独立执行 |

三种结构仅去除两个主动输入 CB，并按指定路径修改，均保留静默 Shift CB、原 B2、六级 Carry 接收链和控制电路。B 的 L6 与 RB3 均未更改。C 不含 Carry 驱动和 PWL 源。
单脉冲工程门槛要求偏置及初态、驱动各级、B1 输入结、目标末态、Carry 链和 B2 接收证据相容，非激励链无额外跨带活动。
A、B 的 B1/B2 末态在原电流带内符合理论，但没有源触发的另一条主动链出现从输出侧向上游排列的相位活动。该项独立拦截，未归因于某个器件。

按用户在单脉冲阶段确认的口径，Shift 静默以控制源、实际输入 LB_SHIFT_MID_B1 和 Shift CB.BJ1 共同检查。
BJ2 只记录，不单独拦截。SINGLE_GATES.json 同时保留初版及修订后结果，使用同一 raw 复核，无重复求解。
各拓扑独立放行。因门槛暂停的行无运行号、测量值和图组。机械 QA 与平台检查分栏，全部 physical_review=PENDING。

| 单脉冲与诊断 | 运行号 | 初态 B1/B2 | 末态 B1/B2 | 平台 | 单脉冲门槛 | 图组 |
|---|---|---|---|---|---|---|
| [CT09_NOCB_JTL_D1_S0](CT09_NOCB_JTL_D1_S0.json) | `20261224_212147_t4xaAs` | 0/0 | 1/0 | REVIEW | HOLD | `plots_ktqp2qxr` |
| [CT09_NOCB_JTL_D1_S1](CT09_NOCB_JTL_D1_S1.json) | `20261224_212224_jm4tih` | 1/0 | 0/1 | REVIEW | HOLD | `plots_4ke3klj1` |
| [CT09_NOCB_JTL_C1_S0](CT09_NOCB_JTL_C1_S0.json) | `20261224_212300_wcNftJ` | 0/0 | 1/0 | REVIEW | HOLD | `plots_nq3tx7b4` |
| [CT09_NOCB_JTL_C1_S1](CT09_NOCB_JTL_C1_S1.json) | `20261224_212338_g8BkWR` | 1/0 | 0/1 | REVIEW | HOLD | `plots_6b53fjx6` |
| [CT10_NOCB_DC_D1_S0](CT10_NOCB_DC_D1_S0.json) | `20261224_212415_y2xFFm` | 0/0 | 1/0 | REVIEW | HOLD | `plots_77xw32ov` |
| [CT10_NOCB_DC_D1_S1](CT10_NOCB_DC_D1_S1.json) | `20261224_212451_hosIql` | 1/0 | 0/1 | REVIEW | HOLD | `plots_ph4p8cy_` |
| [CT10_NOCB_DC_C1_S0](CT10_NOCB_DC_C1_S0.json) | `20261224_212526_WGzH2K` | 0/0 | 1/0 | REVIEW | HOLD | `plots_uoabkibn` |
| [CT10_NOCB_DC_C1_S1](CT10_NOCB_DC_C1_S1.json) | `20261224_212602_xmHJaC` | 1/0 | 0/1 | REVIEW | HOLD | `plots_rwnajdf5` |
| [CT11_NOCB_SINGLE_JTL_D1_S0](CT11_NOCB_SINGLE_JTL_D1_S0.json) | `20261224_212638_boP8n6` | 0/0 | 1/0 | CONSISTENT | PASS | `plots_k6w_34cp` |
| [CT11_NOCB_SINGLE_JTL_D1_S1](CT11_NOCB_SINGLE_JTL_D1_S1.json) | `20261224_212714_noHEjd` | 1/0 | 0/1 | CONSISTENT | PASS | `plots_f9pkuhbo` |

## C · 同一路径的两次源激励

| 工况与诊断 | 运行号 | 源间隔 | 末级间隔 | B_J1 间隔 | 末态 B1/B2 | 平台 | 图组 |
|---|---|---:|---:|---:|---|---|---|
| [CT11_NOCB_SINGLE_JTL_D2_S0_T60](CT11_NOCB_SINGLE_JTL_D2_S0_T60.json) | `20261224_212840_YAvOh6` | 60 | 60.06 | 60.24 | 0/1 | CONSISTENT | `plots_zuheyn1i` |
| [CT11_NOCB_SINGLE_JTL_D2_S1_T60](CT11_NOCB_SINGLE_JTL_D2_S1_T60.json) | `20261224_212916_SiVJqH` | 60 | 59.94 | 59.76 | 1/1 | CONSISTENT | `plots_s2n9efy2` |
| [CT11_NOCB_SINGLE_JTL_D2_S0_T40](CT11_NOCB_SINGLE_JTL_D2_S0_T40.json) | `20261224_212952_csmn8w` | 40 | 40.07 | 40.24 | 0/1 | CONSISTENT | `plots_u9hzx_v0` |
| [CT11_NOCB_SINGLE_JTL_D2_S1_T40](CT11_NOCB_SINGLE_JTL_D2_S1_T40.json) | `20261224_213028_nnDa6e` | 40 | 39.94 | 39.76 | 1/1 | CONSISTENT | `plots_4280qicw` |
| [CT11_NOCB_SINGLE_JTL_D2_S0_T20](CT11_NOCB_SINGLE_JTL_D2_S0_T20.json) | `20261224_213103_fY8akF` | 20 | UNKNOWN | UNKNOWN | 1/0 | REVIEW | `plots_mnv98hd3` |
| [CT11_NOCB_SINGLE_JTL_D2_S1_T20](CT11_NOCB_SINGLE_JTL_D2_S1_T20.json) | `20261224_213139_2wrTEB` | 20 | UNKNOWN | UNKNOWN | 0/1 | REVIEW | `plots_4yh7rtow` |
| [CT11_NOCB_SINGLE_JTL_D2_S0_T08](CT11_NOCB_SINGLE_JTL_D2_S0_T08.json) | `20261224_213216_BgqxjY` | 8 | UNKNOWN | UNKNOWN | 1/0 | REVIEW | `plots_7n6jhoii` |
| [CT11_NOCB_SINGLE_JTL_D2_S1_T08](CT11_NOCB_SINGLE_JTL_D2_S1_T08.json) | `20261224_213256_Anyae1` | 8 | UNKNOWN | UNKNOWN | 0/1 | REVIEW | `plots_f638fmfx` |
| [CT11_NOCB_SINGLE_JTL_D2_S0_T04](CT11_NOCB_SINGLE_JTL_D2_S0_T04.json) | `20261224_213332_0h6vc3` | 4 | UNKNOWN | UNKNOWN | 1/0 | REVIEW | `plots_eszfn_8r` |
| [CT11_NOCB_SINGLE_JTL_D2_S1_T04](CT11_NOCB_SINGLE_JTL_D2_S1_T04.json) | `20261224_213407_iZZt7w` | 4 | UNKNOWN | UNKNOWN | 0/1 | REVIEW | `plots_476fwkbo` |

## 诊断口径

- 各列时间单位 ps。bias 初始窗 [50,75)，预置窗 [75,150)，initial 初态窗 [150,165)，COUNT 及恢复 [165,300)，formal 诊断窗 [165,330)，final 稳态 [300,340)，tail [340,350)。正式源 180 ps，S1 另在 80 ps 预置。4 ps 工况合并 184 ps 同值零端点。源的峰时刻取正向平台首个最大样点，未将源间隔填作末级实测间隔。
- V 以探针正端指向负端，节点对地。电感电流按器件首端至次端。实际方向逐项见 PROBE_MAP。公共 LB_T1_I_B1 电压只测一次。连续达到 ±0.30 mV 阈值的正负段各取首个极值；负峰以绝对幅值记录。支路电流保留带符号最大、最小值及对应首样点时刻。
- 预置和正式窗口分别相对前一静态窗的展开相位中位数计算半整数带，原相位单位 rad。跨带为 floor(相对相位圈数 + 0.5) 改变的第一个原始样点。逐结用实际时间列对同端点、同窗同方向电压作有符号梯形积分，除以 Φ₀ = 2.067833848×10⁻¹⁵ Wb。相位净增量和面积与预期的偏差限 0.20，二者残差限 0.03 圈。记录正向、反向跨带，未以任何单项推断有效 SFQ 数量。
- A、B 只记录两条独立支路的活动，不为单脉冲工况计算双路间隔。C 的 delta_last_stage_ps 取末级 BJ1 第二次与第一次正向跨带时间之差，delta_T1_ps 用同法单独取 B_J1。仅在同结两次正向跨带、无反向回跨且同结积分和相位净增量相容时给数值。缺失或含混记 UNKNOWN。NONE 表示窗内没有该标记，N/A 表示操作或器件不存在。不是历史两路 CB 电压峰的时间差。
- B1/B2 L9 参考中心 20.274、191.4931 µA，半宽为中心差的 1/3；每窗全部样点均须在同一带，否则标 UNKNOWN。沿用 D²FF 和 Result 的原电流带。初期或末段异常保留原样。comparison_flags 只标示与理论的证据差异，不能据此判断是发生器、负载还是 T1 引起。双脉冲异常不触发重试。
- 同时检查 [300,350) 的非偏置电压活动及最终两个窗口的存储带变化。历史条目仅引用原登记，不复制波形。服务器只读复算命令为 `../python/bin/python3 -I -B tools/bvm_v2/ct_v5_index.py <新目录>`。
