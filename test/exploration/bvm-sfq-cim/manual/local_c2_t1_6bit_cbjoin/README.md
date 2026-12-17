# C2 J1221 Local 与六位 T1：双 CB 支路汇合

[325 JJ F2 计算单元阶段基准](../../baselines/CIM_325JJ_F2_V1/README.md) · [冻结网表](../../baselines/CIM_325JJ_F2_V1/deck.cir) · [11 组归档索引](../../baselines/CIM_325JJ_F2_V1/RUN_INDEX.csv)

B1～B3 的列末 CB 和前级 Carry CB 输出直接接到 T1_I_B1～B3。每条进位均保留一段 sJTL 后接一个 CB；三个共同输入节点各自只连接两个 CB 输出和一个 T1 输入引脚。B0 仍由 OUT_C0 直入，B4/B5 仅接前级进位。六条 CLK、T1 偏置、SUM 缓冲、B5 溢出链以及全部五组激励与前一批一致。按 15 ps 清零、65/115/165/215 ps 行写、265 ps 选行读、400 ps 六个时钟源同步触发、480 ps 停止。零权重组沿用仅 WL 正脉冲的行写槽位。

取自 [V9 实际网表](../../../sfq_clock_two_read_v1/final_runs/V9_analysis/deck.cir) 的是 CB 输出汇接原则。本轮 Carry 支路的 sJTL 数沿用本项目上轮固定值。六份默认图沿用 [V9 绘图脚本](../../../sfq_clock_two_read_v1/final_runs/V9_analysis/run.sh) 的 stacked 组织。

| HTML | 观察位置 |
|---|---|
| res.html | 六位缓冲 SUM，B0→B5 |
| bvm_res.html | 四列 LINK_3_Ci，Local 最后 sJTL 之后、末级 CB 之前 |
| t1_in.html | 六个 T1 实际总输入：OUT_C0，然后 T1_I_B1～B5 |
| carry.html | 六个 T1 原始 C 引脚 |
| t1_merge.html | 五条 CARRY_MID_Bi，Carry sJTL 之后、Carry CB 之前 |
| control.html | WL、BL、SE 行/列总源，再列 B0 时钟触发源和实际 CLK 引脚 |

[全部探针及端点](PROBE_MAP.csv) · [冻结输入源与哈希](SOURCE_MANIFEST.json)。六条实际 CLK、L9、内部 JJ 相位、末级 C_B5 及 OVF_OUT 均保留在 raw.csv 中。

## 运行与证据

实际求解输入提交为 `8308221098726c80550cdeecba9513ea0fdaed5b`。每个 case 一次求解。下表 Y 为理论登记值。

| 工况 | W | X | 理论 Y | run ID / 本地 CSV 与 HTML | 常用图 |
|---|---|---|---:|---|---|
| [ACC6_Y00_U0_X1111](ACC6_Y00_U0_X1111/README.md) | 0000/0000/0000/0000 | 1111 | 0 | [20261211_164617_cEbhTH](ACC6_Y00_U0_X1111/results/20261211_164617_cEbhTH/) | [Local](ACC6_Y00_U0_X1111/results/20261211_164617_cEbhTH/bvm_res.html) · [T1 输入](ACC6_Y00_U0_X1111/results/20261211_164617_cEbhTH/t1_in.html) · [六位 SUM](ACC6_Y00_U0_X1111/results/20261211_164617_cEbhTH/res.html) |
| [ACC6_Y15_ALL1_X1000](ACC6_Y15_ALL1_X1000/README.md) | 1111/1111/1111/1111 | 1000 | 15 | [20261211_164626_O58kyZ](ACC6_Y15_ALL1_X1000/results/20261211_164626_O58kyZ/) | [Local](ACC6_Y15_ALL1_X1000/results/20261211_164626_O58kyZ/bvm_res.html) · [T1 输入](ACC6_Y15_ALL1_X1000/results/20261211_164626_O58kyZ/t1_in.html) · [六位 SUM](ACC6_Y15_ALL1_X1000/results/20261211_164626_O58kyZ/res.html) |
| [ACC6_Y30_CHECKER_X1111](ACC6_Y30_CHECKER_X1111/README.md) | 1010/0101/1010/0101 | 1111 | 30 | [20261211_164635_bAWAXn](ACC6_Y30_CHECKER_X1111/results/20261211_164635_bAWAXn/) | [Local](ACC6_Y30_CHECKER_X1111/results/20261211_164635_bAWAXn/bvm_res.html) · [T1 输入](ACC6_Y30_CHECKER_X1111/results/20261211_164635_bAWAXn/t1_in.html) · [六位 SUM](ACC6_Y30_CHECKER_X1111/results/20261211_164635_bAWAXn/res.html) |
| [ACC6_Y49_STAIR_X1111](ACC6_Y49_STAIR_X1111/README.md) | 1111/0111/0011/0001 | 1111 | 49 | [20261211_164648_ThSrN5](ACC6_Y49_STAIR_X1111/results/20261211_164648_ThSrN5/) | [Local](ACC6_Y49_STAIR_X1111/results/20261211_164648_ThSrN5/bvm_res.html) · [T1 输入](ACC6_Y49_STAIR_X1111/results/20261211_164648_ThSrN5/t1_in.html) · [六位 SUM](ACC6_Y49_STAIR_X1111/results/20261211_164648_ThSrN5/res.html) |
| [ACC6_Y60_ALL1_X1111](ACC6_Y60_ALL1_X1111/README.md) | 1111/1111/1111/1111 | 1111 | 60 | [20261211_164658_rGkwCh](ACC6_Y60_ALL1_X1111/results/20261211_164658_rGkwCh/) | [Local](ACC6_Y60_ALL1_X1111/results/20261211_164658_rGkwCh/bvm_res.html) · [T1 输入](ACC6_Y60_ALL1_X1111/results/20261211_164658_rGkwCh/t1_in.html) · [六位 SUM](ACC6_Y60_ALL1_X1111/results/20261211_164658_rGkwCh/res.html) |

五组均退出 0，生成六个指定页面，所有轨道的完整采样与 raw 核对一致。每组 47,999 个样点、144 列，时间严格递增，实际范围 0–479.99 ps。各组的 raw 和 ZIP 字节数及 SHA-256 见[交付索引](RUN_INDEX.csv)。

## Y60 满载 B1 Carry 支路 sJTL 总数对照

实际求解输入提交为 `f76cf44507cef9956bd07dab5a4e492fc11bc79e`。两组的电气改动均限于 B1 Carry 的串联 sJTL；各级传播相位见各自 raw.csv。默认六页继续使用基准共享脚本。

| 支路总数 B1→B5 | 运行目录 | Local CB 前 | Carry CB 前 | 总输入 | 六位 SUM |
|---|---|---|---|---|---|
| 3,1,1,1,1 | [20261211_170819_NpC9DX](ACC6_Y60_CBJOIN_CARRY31111/results/20261211_170819_NpC9DX/) | [bvm_res](ACC6_Y60_CBJOIN_CARRY31111/results/20261211_170819_NpC9DX/bvm_res.html) | [t1_merge](ACC6_Y60_CBJOIN_CARRY31111/results/20261211_170819_NpC9DX/t1_merge.html) | [t1_in](ACC6_Y60_CBJOIN_CARRY31111/results/20261211_170819_NpC9DX/t1_in.html) | [res](ACC6_Y60_CBJOIN_CARRY31111/results/20261211_170819_NpC9DX/res.html) |
| 5,1,1,1,1 | [20261211_170832_Md46a7](ACC6_Y60_CBJOIN_CARRY51111/results/20261211_170832_Md46a7/) | [bvm_res](ACC6_Y60_CBJOIN_CARRY51111/results/20261211_170832_Md46a7/bvm_res.html) | [t1_merge](ACC6_Y60_CBJOIN_CARRY51111/results/20261211_170832_Md46a7/t1_merge.html) | [t1_in](ACC6_Y60_CBJOIN_CARRY51111/results/20261211_170832_Md46a7/t1_in.html) | [res](ACC6_Y60_CBJOIN_CARRY51111/results/20261211_170832_Md46a7/res.html) |

两组每份 raw 含 47,999 个实存样点，实际范围 0–479.99 ps。两次执行的原始时间轴均在 0.17–0.19 ps 处跨过一个标称采样点。求解及绘图退出码均为 0。[逐包字节数及 SHA-256](RUN_INDEX.csv)

## Y60 满载 B2、B3 Carry 各五级

[55511 手动工况](ACC6_Y60_CBJOIN_CARRY55511/README.md) 基于 51111。输入提交 `d2eefe254f42dd2cdd0ec61d5f84e009fe7c8d6a`，run ID [20261211_172240_xHPtM5](ACC6_Y60_CBJOIN_CARRY55511/results/20261211_172240_xHPtM5/)。B2、B3 各增加四级 sJTL 和四条 BJ1 相位探针。其余输入及默认六页与父工况一致。[Local 末级 CB 前](ACC6_Y60_CBJOIN_CARRY55511/results/20261211_172240_xHPtM5/bvm_res.html) · [Carry CB 前](ACC6_Y60_CBJOIN_CARRY55511/results/20261211_172240_xHPtM5/t1_merge.html) · [T1 总输入](ACC6_Y60_CBJOIN_CARRY55511/results/20261211_172240_xHPtM5/t1_in.html) · [六位 SUM](ACC6_Y60_CBJOIN_CARRY55511/results/20261211_172240_xHPtM5/res.html) · [运行索引和哈希](RUN_INDEX.csv)

## 55511 进位网络的四组权重／输入补测

实际求解输入提交为 `92e50e04b9b950afd222675d17b9971e4284b490`。四组共用 Y60 55511 的网表、器件和探针；各自的 stimulus.inc 取自旧 CBJOIN 同工况的运行快照。Y60 引用既有运行。

| 工况与输入清单 | W | X | 理论 Y | run ID / 本地结果 | 六位 SUM |
|---|---|---|---:|---|---|
| [ACC6_Y00_CBJOIN_CARRY55511](ACC6_Y00_CBJOIN_CARRY55511/README.md) | 0000/0000/0000/0000 | 1111 | 0 | [20261211_174009_9B7vvR](ACC6_Y00_CBJOIN_CARRY55511/results/20261211_174009_9B7vvR/) | [res.html](ACC6_Y00_CBJOIN_CARRY55511/results/20261211_174009_9B7vvR/res.html) |
| [ACC6_Y15_CBJOIN_CARRY55511](ACC6_Y15_CBJOIN_CARRY55511/README.md) | 1111/1111/1111/1111 | 1000 | 15 | [20261211_174019_zKC4HN](ACC6_Y15_CBJOIN_CARRY55511/results/20261211_174019_zKC4HN/) | [res.html](ACC6_Y15_CBJOIN_CARRY55511/results/20261211_174019_zKC4HN/res.html) |
| [ACC6_Y30_CBJOIN_CARRY55511](ACC6_Y30_CBJOIN_CARRY55511/README.md) | 1010/0101/1010/0101 | 1111 | 30 | [20261211_174029_4SIQnb](ACC6_Y30_CBJOIN_CARRY55511/results/20261211_174029_4SIQnb/) | [res.html](ACC6_Y30_CBJOIN_CARRY55511/results/20261211_174029_4SIQnb/res.html) |
| [ACC6_Y49_CBJOIN_CARRY55511](ACC6_Y49_CBJOIN_CARRY55511/README.md) | 1111/0111/0011/0001 | 1111 | 49 | [20261211_174039_v1VsOY](ACC6_Y49_CBJOIN_CARRY55511/results/20261211_174039_v1VsOY/) | [res.html](ACC6_Y49_CBJOIN_CARRY55511/results/20261211_174039_v1VsOY/res.html) |

每组 47,999 个样点、156 列，完整保留 0–479.99 ps 的实存时间轴。求解及绘图退出码均为 0。每组只归档一个仅含 raw.csv 的 ZIP；各包大小和 SHA-256 见[运行索引](RUN_INDEX.csv)。

## 55511 新增功能与 CLK 时序工况

[Part A：19 组功能覆盖](CARRY55511_PartA/README.md) · [Part B：6 组 CLK 时序](CARRY55511_PartB/README.md)。各批次独立登记并分别归档 raw-only ZIP。

## A2_W05_Y49 · B2→B3 进位延迟对照

输入提交 `c1ca130fc2f2092100758f00d25c9e49eb4610a2`。三组均从 [A2_W05_Y49](CARRY55511_PartA/A2_W05_Y49/README.md) 的 55511 实际输入继承，目标 W=0001/0011/0111/1111，X=1111，理论 Y=49（110001）。B1→B5 的 sJTL 总数由工况名中的五位数字表示，新增 BJ1 相位从原 156 列之后依次追加。CARRY_MID_B3 对应末级 sJTL 输出。

| 工况 | run ID 与本地文件 | 主要图页 | 归档核验 |
|---|---|---|---|
| [CARRY55611](CARRY55611/README.md) | [20261216_104752_SOOZNW](CARRY55611/results/20261216_104752_SOOZNW/) | [Local CB 前](CARRY55611/results/20261216_104752_SOOZNW/bvm_res.html) · [Carry CB 前](CARRY55611/results/20261216_104752_SOOZNW/t1_merge.html) · [T1 总输入](CARRY55611/results/20261216_104752_SOOZNW/t1_in.html) · [SUM](CARRY55611/results/20261216_104752_SOOZNW/res.html) | [SHA-256](CARRY55611/handoff/PACKAGE_QA.json) |
| [CARRY55711](CARRY55711/README.md) | [20261216_104802_u6JjLM](CARRY55711/results/20261216_104802_u6JjLM/) | [Local CB 前](CARRY55711/results/20261216_104802_u6JjLM/bvm_res.html) · [Carry CB 前](CARRY55711/results/20261216_104802_u6JjLM/t1_merge.html) · [T1 总输入](CARRY55711/results/20261216_104802_u6JjLM/t1_in.html) · [SUM](CARRY55711/results/20261216_104802_u6JjLM/res.html) | [SHA-256](CARRY55711/handoff/PACKAGE_QA.json) |
| [CARRY55811](CARRY55811/README.md) | [20261216_104813_crtwbG](CARRY55811/results/20261216_104813_crtwbG/) | [Local CB 前](CARRY55811/results/20261216_104813_crtwbG/bvm_res.html) · [Carry CB 前](CARRY55811/results/20261216_104813_crtwbG/t1_merge.html) · [T1 总输入](CARRY55811/results/20261216_104813_crtwbG/t1_in.html) · [SUM](CARRY55811/results/20261216_104813_crtwbG/res.html) | [SHA-256](CARRY55811/handoff/PACKAGE_QA.json) |

[55711 功能回归：24 组新增及 W05 历史引用](CARRY55711_Regression/README.md)

[55711 一次装载、五轮连续计算 R1–R4](CARRY55711_Continuous/README.md)

[55711 连续计算 R1/R4：D100、D090、D080 六组时序对照](CARRY55711_Continuous_D/README.md)

[55711 连续计算 R1/R4 D090 下 T150、T140、T130 六组时序对照](CARRY55711_Continuous_T/README.md)

[55711 D090/T140 连续回归和 INT4 输入位平面](CARRY55711_D090_T140_INT4/README.md)

[55711 连续计算 R1/R4 D090 下 T120、T110、T100 六组重叠计算](CARRY55711_D090_Overlap_A/README.md)

[55711 连续计算 R1/R4 T100 下 D085、D080 四组重叠计算](CARRY55711_T100_Overlap_A/README.md)

[55711 方案 B 分级时钟 R1、R4、M3 各两组](CARRY55711_Split_CLK_B/README.md)

[T100 分级时钟 Carry 对照 55711、55611、54711](Carry_T100_Split_Comparison/README.md)

[55711 分级时钟 T100 每位 SUM 单只 jtl2 对照](CARRY55711_SUM_1JTL2/README.md)

[325 JJ T100 回归与混合权重验证](CARRY55711_325JJ_T100_Functional/README.md)

[325 JJ R7 时序对照 F1 和 F2](CARRY55711_325JJ_R7_Timing/README.md)

[325 JJ F2 回归与 R7 长进位链](CARRY55711_325JJ_F2_Regression/README.md)

[325 JJ F2 历史回归 R2、M2、R5、R6](CARRY55711_325JJ_F2_Final_Regression/README.md)
