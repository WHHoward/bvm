# R3 · 4×4 C2 BVM、十位 T1 与 D²FF 集成

首例为 [P32](P32/README.md)。[实际网表](P32/deck.cir) · [激励](P32/stimulus.inc) · [原型及冻结源](P32/sources_work/) · [输入配置](P32/CASE_MANIFEST.json) · [来源清单](P32/SOURCE_MANIFEST.json) · [运行索引](RUN_INDEX.csv) · [窗口图索引](HTML_INDEX.csv)

## 全一权重对照

[D60](D60/README.md) · [H540](H540/README.md) · [逐页数据量、路径与校验值](STATE_PLOT_INDEX.csv) · [本地离线包](HTML_PACKAGES.csv)

基底 `bf3f9f5dee2c350efec77e0be25811fe6f19b57f`。D60、H540 继承 P32 的实际网表及器件，时钟源和偏置完全相同。BL 在 65、115、165、215 ps 四次行写入时均选中全部四列。P3→P0 的 SE 源槽依次为 400、1200、2000、2800 ps。零位平面以 SE_OFF 标识，保留后续 READ/SHIFT。结果、溢出与移出均由人工判读。H540 外层脚本在求解命令后异常退出，JoSIM 退出码未知，已使用完整 raw 恢复绘图，详见 H540 运行说明。

三张状态图覆盖 [0,3800) ps。各页对十路原始电流逐行比较 float64 位模式，保留首末点及任一通道变化的前后两点，只省略完全恒定平台的内部行。派生 CSV 使用 17 位有效数字，逐值回读核验。按前一保留行恢复所有被省略的电流样点后，与原十路电流逐位一致。OUT 在 [3540,3660) ps 保留全部 12,000 点。八个页面均在 Chrome 验证离线加载、轨道、缩放和还原。解压本地 HTML 包时保留同目录 plotly.min.js。Drive 仅存 raw.csv 压缩包。历史 P32 绘图入口及原图保持不变。

## 连接与计数

基底 `6189c1edb1e5f4333f9a692ee95225eb49454f58`。复用 [CIM_325JJ_F2_V1](../../baselines/CIM_325JJ_F2_V1/README.md) 的阵列、BQ、Local、T1 和驱动源件。四行共享 WL、SE，四列共享 BL。每格 SL 接独立 BQ。每列 J1221，末级 CB 直接接本列 T1.I，原 OUT_C0 仅改名为 T1_I_B0。B1～B3 分别由 Local、Carry 和移位三条 CB 输出汇接，B4～B9 由 Carry 与移位两条 CB 输出汇接。无 Fixed4 外部输入支路。Carry 共 23 只单结 sJTL，按目标 B1→B9 为 5、5、7、1、1、1、1、1、1。

T1.S 经一只 jtl2 接同位 D²FF.A。低九位 Q_SHIFT 经一只 jtl2 和一只 CB 回填高一位。D²FF 的 Q_OUT 经一只 jtl2 接同位普通结果 DFF.a。后者 q 经一只 jtl2 接 OUT_Bi。B9.Q_SHIFT 经一只 jtl2 接 SHIFT_SPILL，B9.C 经两只 jtl2 接 OVF_OUT。十二个数据端各有 12 Ω 终端，转存节点无并联测试负载。最高位不回绕。

| 子电路 | 实例 | JJ/实例 | JJ 合计 |
|---|---:|---:|---:|
| C2 BVM |16|5|80|
| BQ |16|3|48|
| sJTL |47|1|47|
| CB |34|2|68|
| T1 |10|11|110|
| D2FF_FIG11_PROTO |10|10|100|
| THmitll_DFF |10|7|70|
| jtl2 |82|2|164|
| dcsfq2 |20|3|60|
| 合计 |245| |747|

按顶层实例展开对应子电路中的有效 B 元件计数。jtl2 共 82 只，其中控制 40、数据 42。D²FF 源按附件复制，五端顺序为 A、CLK_SHIFT、CLK_OUT、Q_SHIFT、Q_OUT。直接采用独立原型的六项调用方设定，L_OUT_ASSUMED 和 L_INNER_ASSUMED 为 1.97、0.1 pH，R250_ASSUMED 和 R259_ASSUMED 为 2.7439617672、2.6486117444 Ω，IB_SIDE 和 IB_CENTER 为 161、296 µA，20 ps 建立。模型采用相同 jjmit 定义，保留显式分流。上述参数包括原型假设，未作工艺校准。每位 T1 三路偏置均在 10 ps 升至 1.8 mV。

| 操作 | 唯一信号源 | 公共节点 | 每位本地接口 | 幅值和上升/保持/下降 |
|---|---|---|---|---|
| READ_T1 | V_READ_SHARED | CTRL_READ_RAW | 2 Ω → dcsfq2 → jtl2 → READ_Bi | 1.2 mV，1/2/1 ps |
| SHIFT | V_SHIFT_SHARED | CTRL_SHIFT_RAW | jtl2 → SHIFT_D2_Bi | 1.033916924 mV，1/1/1 ps |
| DONE | V_DONE_SHARED | CTRL_DONE_RAW | jtl2 → DONE_D2_Bi | 1.033916924 mV，1/1/1 ps |
| SAMPLE | V_SAMPLE_SHARED | CTRL_SAMPLE_RAW | 2 Ω → dcsfq2 → jtl2 → SAMPLE_RESULT_Bi | 1.2 mV，1/2/1 ps |

四个独立公共理想电压源各接十条支路。未实现片上 SFQ 时钟分配。SHIFT 与 DONE 分阶段互斥。源触发时间和实际引脚到达时间需分开查看。
