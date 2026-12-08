# E2 sJTL 数量对照执行记录

10 个 A01 工况的 JoSIM 退出码均为 0。机械与可视化 QA 均为 PASS。原 Phase 1 两份对照 raw 的哈希复核一致。

| 工况及探针映射 | sJTL 数 C0→C3 | 输入 | 读起点/终点 ps | raw 通道数 | 样本数 | OUT 最后超限样点 ps | OUT 末段峰值 µV | 末段最大电压 µV | 末段最大电流偏差 µA | 末段记录 |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [E2_REF_200PS_W1111_X1111_A01](runs/E2_REF_200PS_W1111_X1111_A01/probe_manifest.csv) | [1,1,1,1] | 1111 | 200/400 | 98 | 39999 | 238.33 | 8.089e-06 | 0.01467 | 0.002176 | TAIL_WITHIN_LIMITS |
| [E2_REF_110PS_W1111_X1111_A01](runs/E2_REF_110PS_W1111_X1111_A01/probe_manifest.csv) | [1,1,1,1] | 1111 | 110/200 | 98 | 19999 | 148.34 | 0.02759 | 3.188 | 0.4244 | TAIL_WITHIN_LIMITS |
| [E2_SJTL_1211_W1111_X1110_A01](runs/E2_SJTL_1211_W1111_X1110_A01/probe_manifest.csv) | [1,2,1,1] | 1110 | 110/200 | 103 | 19999 | 158.51 | 0.1798 | 3.186 | 0.424 | TAIL_WITHIN_LIMITS |
| [E2_SJTL_1211_W1111_X1111_A01](runs/E2_SJTL_1211_W1111_X1111_A01/probe_manifest.csv) | [1,2,1,1] | 1111 | 110/200 | 103 | 19999 | 158.66 | 0.1846 | 3.186 | 0.424 | TAIL_WITHIN_LIMITS |
| [E2_SJTL_1121_W1111_X1110_A01](runs/E2_SJTL_1121_W1111_X1110_A01/probe_manifest.csv) | [1,1,2,1] | 1110 | 110/200 | 103 | 19999 | 159.24 | 0.2053 | 3.188 | 0.4244 | TAIL_WITHIN_LIMITS |
| [E2_SJTL_1121_W1111_X1111_A01](runs/E2_SJTL_1121_W1111_X1111_A01/probe_manifest.csv) | [1,1,2,1] | 1111 | 110/200 | 103 | 19999 | 159.12 | 0.2008 | 3.188 | 0.4244 | TAIL_WITHIN_LIMITS |
| [E2_SJTL_1221_W1111_X1110_A01](runs/E2_SJTL_1221_W1111_X1110_A01/probe_manifest.csv) | [1,2,2,1] | 1110 | 110/200 | 108 | 19999 | 160.20 | 0.2453 | 3.186 | 0.424 | TAIL_WITHIN_LIMITS |
| [E2_SJTL_1221_W1111_X1111_A01](runs/E2_SJTL_1221_W1111_X1111_A01/probe_manifest.csv) | [1,2,2,1] | 1111 | 110/200 | 108 | 19999 | 160.20 | 0.2453 | 3.186 | 0.424 | TAIL_WITHIN_LIMITS |
| [E2_SJTL_1222_W1111_X1110_A01](runs/E2_SJTL_1222_W1111_X1110_A01/probe_manifest.csv) | [1,2,2,2] | 1110 | 110/200 | 113 | 19999 | 161.76 | 0.3151 | 3.186 | 0.424 | TAIL_WITHIN_LIMITS |
| [E2_SJTL_1222_W1111_X1111_A01](runs/E2_SJTL_1222_W1111_X1111_A01/probe_manifest.csv) | [1,2,2,2] | 1111 | 110/200 | 113 | 19999 | 161.83 | 0.3198 | 3.186 | 0.424 | TAIL_WITHIN_LIMITS |

所有 raw 由 0 ps 起，末样点为 199.99 或 399.99 ps。额定间隔为 0.01 ps，0.17→0.19 ps 处保留一段 0.02 ps。OUT 超限按绝对值 10 µV 记最后一个存储样点。末段电压和电流检查使用最后 20 ps，电流偏差以读前 20 ps 的逐通道均值为基准。限值分别为 10 µV 和 1 µA，逐通道数据和超限清单见 [tail_coverage.json](analysis/tail_coverage.json)。

科研解释为 NOT PERFORMED，收敛和敏感性为 UNKNOWN。执行状态为 AWAITING_SCIENTIFIC_REVIEW。
