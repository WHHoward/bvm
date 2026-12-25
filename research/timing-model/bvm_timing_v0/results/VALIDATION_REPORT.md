# Timing V0 · 历史验证

同一 COUNT 的两个模式共享实测初态。A 回放列端主峰，B 只用权重、行掩码和冻结表。两个模式均不以历史进位作为模型输入。保留错误状态，按窗口和拓扑分组，不声称独立盲测。

误差为预测减历史，单位 ps。ready_minus_band 为工程就绪估计相对实测末态带建立的偏差，全程未离带的窗口单列。其余分组按相同起止标记配对。

|组别|标记|数目|Bias|MAE|RMSE|P95 绝对值|最大绝对值|
|---|---|---:|---:|---:|---:|---:|---:|
|CT12|J11_to_next_J1|11|0.3418|0.3418|0.3694|0.59|0.68|
|CT12|J1_to_J11|11|-0.5927|0.7745|0.8059|0.92|0.94|
|CT12|J1_to_next_J1|11|-0.2509|0.6473|0.7193|1.15|1.58|
|CT12|source_to_J11_B1|11|-0.2473|0.5582|0.6107|0.995|1.27|
|CT12|source_to_J1_B1|22|0.3732|0.4105|0.4259|0.5395|0.55|
|CT12|source_to_J1_B2|11|0.0945|0.4473|0.6912|1.445|1.95|
|CT13|J11_to_next_J1|16|0.4562|0.4562|0.5098|0.69|0.69|
|CT13|J1_to_J11|16|0.0688|0.9688|0.9713|1.0525|1.06|
|CT13|J1_to_next_J1|16|0.525|1.1963|1.3065|1.74|1.74|
|CT13|source_to_J11_B1|16|-0.0312|1.9925|2.0808|2.83|2.98|
|CT13|source_to_J1_B1|32|-0.1153|1.1116|1.2597|2.046|2.25|
|CT13|source_to_J1_B2|16|0.425|2.22|2.3382|3.265|3.46|
|CT14|J11_to_next_J1|42|0.4193|0.5826|0.744|1.615|1.91|
|CT14|J1_to_J11|42|0.1174|0.6702|0.7782|1.426|1.45|
|CT14|J1_to_next_J1|42|0.5367|1.0214|1.2752|2.492|2.74|
|CT14|source_to_J11_B1|42|0.5605|0.8014|0.9032|1.3795|1.38|
|CT14|source_to_J11_B2|18|1.3611|1.6478|1.9252|3.179|3.4|
|CT14|source_to_J1_B1|84|0.2611|0.3487|0.4475|0.9385|0.95|
|CT14|source_to_J1_B2|42|0.9798|1.2402|1.4639|2.567|2.81|
|CT15|CB_to_J1_S0|2|0.11|0.11|0.11|0.11|0.11|
|CT15|CB_to_J1_S1|2|-0.02|0.02|0.02|0.02|0.02|
|CT15|source_to_C_CB_peak|26|0.0562|0.1715|0.1934|0.2975|0.34|
|CT15|source_to_D_CB_peak|26|-0.1423|0.1423|0.1432|0.16|0.16|
|CT15|source_to_J11_B1|22|-0.4832|3.0014|3.9913|7.3685|7.95|
|CT15|source_to_J1_B1|26|-0.9212|2.0635|3.4312|7.305|7.89|
|CT15|source_to_J1_B2|22|-0.1591|3.0973|4.0073|7.1185|7.71|
|CT16|CB_to_J1_S0|2|0.05|0.05|0.05|0.05|0.05|
|CT16|CB_to_J1_S1|2|-0.03|0.03|0.03|0.03|0.03|
|CT16|source_to_C_CB_peak|14|0.0571|0.1943|0.2177|0.364|0.39|
|CT16|source_to_D_CB_peak|14|-0.1429|0.1429|0.1443|0.16|0.16|
|CT16|source_to_J11_B1|10|0.172|0.648|0.8002|1.454|1.94|
|CT16|source_to_J1_B1|12|-0.1567|0.2383|0.3548|0.733|1.03|
|CT16|source_to_J1_B2|10|0.518|0.694|0.9505|1.804|2.29|
|CT17|CB_to_J1_S0|2|-0.01|0.01|0.01|0.01|0.01|
|CT17|CB_to_J1_S1|2|-0.02|0.02|0.02|0.02|0.02|
|CT17|source_to_C_CB_peak|14|0.0529|0.1929|0.2145|0.354|0.38|
|CT17|source_to_D_CB_peak|14|-0.1457|0.1457|0.1471|0.16|0.16|
|CT17|source_to_J11_B1|10|2.133|2.133|2.2999|3.6195|4.11|
|CT17|source_to_J1_B1|12|-0.1442|0.2558|0.3291|0.7105|0.76|
|Mode_A|J1_phase|1748|1.5035|1.763|2.3448|4.1|6.18|
|Mode_A|READ_first_pin|240|0.1783|0.2383|0.2398|0.25|0.25|
|Mode_A|READ_pin_030|2400|-0.0271|0.2103|0.2125|0.25|0.25|
|Mode_A|carry_peak|665|2.587|2.6038|2.9599|4.45|5.98|
|Mode_A|ready_minus_band|190|7.3513|7.4674|7.8089|11.1235|14.6|
|Mode_A|ready_minus_band_different|4|1.3475|6.8625|7.3178|10.2965|11.03|
|Mode_A|ready_minus_band_matched|186|7.4804|7.4804|7.8191|11.155|14.6|
|Mode_B|J1_phase|1748|1.5613|1.886|2.4505|4.29|6.42|
|Mode_B|READ_first_pin|240|0.1783|0.2383|0.2398|0.25|0.25|
|Mode_B|READ_pin_030|2400|-0.0271|0.2103|0.2125|0.25|0.25|
|Mode_B|carry_peak|665|2.766|2.79|3.1331|4.676|6.28|
|Mode_B|data_peak|1765|0.0096|0.329|0.6116|1.22|3.58|
|Mode_B|ready_minus_band|190|7.3985|7.5147|7.843|11.02|14.56|
|Mode_B|ready_minus_band_different|4|0.7662|6.2862|6.9489|10.2255|11.04|
|Mode_B|ready_minus_band_matched|186|7.5412|7.5412|7.8611|11.02|14.56|
|TS07_to_TS08|array_gap|92|0.2429|0.7655|1.0625|2.41|3.01|
|TS07_to_TS08|array_peak|166|-0.0796|0.6939|1.0253|2.58|2.61|
|TS08_to_TS07|array_gap|86|-0.1287|0.7611|1.0645|2.415|2.435|
|TS08_to_TS07|array_peak|147|0.0028|0.586|0.8764|2.495|2.59|
|joint_backtest|array_gap|204|-0.0683|0.3937|0.7324|2.2225|2.42|
|joint_backtest|array_peak|353|-0.068|0.2801|0.5801|1.22|2.59|

## 跨支路筛查

同支路未标定提示单独保留。表中用 local_input 对照实际初态加本次输入，sequence 对照完整理论序列。仅跨支路峰间隔严格小于门限才标记。CT 的标签只比较 B1 末态。

|组别|对照|策略|ps|一致未标|一致有标|差异有标|漏报|未知|
|---|---|---|---:|---:|---:|---:|---:|---:|
|CT15|B1_terminal_band|interval|5|6|5|13|0|0|
|CT15|B1_terminal_band|interval|6|6|5|13|0|0|
|CT15|B1_terminal_band|interval|8|4|7|13|0|0|
|CT15|B1_terminal_band|interval|10|2|9|13|0|0|
|CT15|B1_terminal_band|nominal|5|6|5|13|0|0|
|CT15|B1_terminal_band|nominal|6|6|5|13|0|0|
|CT15|B1_terminal_band|nominal|8|4|7|13|0|0|
|CT15|B1_terminal_band|nominal|10|2|9|13|0|0|
|CT16|B1_terminal_band|interval|5|4|0|8|0|0|
|CT16|B1_terminal_band|interval|6|4|0|8|0|0|
|CT16|B1_terminal_band|interval|8|2|2|8|0|0|
|CT16|B1_terminal_band|interval|10|2|2|8|0|0|
|CT16|B1_terminal_band|nominal|5|4|0|8|0|0|
|CT16|B1_terminal_band|nominal|6|4|0|8|0|0|
|CT16|B1_terminal_band|nominal|8|2|2|8|0|0|
|CT16|B1_terminal_band|nominal|10|2|2|8|0|0|
|CT17|B1_terminal_band|interval|5|4|0|8|0|0|
|CT17|B1_terminal_band|interval|6|4|0|8|0|0|
|CT17|B1_terminal_band|interval|8|2|2|8|0|0|
|CT17|B1_terminal_band|interval|10|2|2|8|0|0|
|CT17|B1_terminal_band|nominal|5|4|0|8|0|0|
|CT17|B1_terminal_band|nominal|6|4|0|8|0|0|
|CT17|B1_terminal_band|nominal|8|2|2|8|0|0|
|CT17|B1_terminal_band|nominal|10|2|2|8|0|0|
|Mode_A|local_input|interval|5|221|15|4|0|0|
|Mode_A|local_input|interval|6|216|20|4|0|0|
|Mode_A|local_input|interval|8|190|46|4|0|0|
|Mode_A|local_input|interval|10|178|58|4|0|0|
|Mode_A|local_input|nominal|5|234|2|1|3|0|
|Mode_A|local_input|nominal|6|232|4|1|3|0|
|Mode_A|local_input|nominal|8|229|7|1|3|0|
|Mode_A|local_input|nominal|10|216|20|4|0|0|
|Mode_A|sequence|interval|5|219|12|7|2|0|
|Mode_A|sequence|interval|6|215|16|8|1|0|
|Mode_A|sequence|interval|8|189|42|8|1|0|
|Mode_A|sequence|interval|10|177|54|8|1|0|
|Mode_A|sequence|nominal|5|229|2|1|8|0|
|Mode_A|sequence|nominal|6|227|4|1|8|0|
|Mode_A|sequence|nominal|8|224|7|1|8|0|
|Mode_A|sequence|nominal|10|215|16|8|1|0|
|Mode_B|local_input|interval|5|177|59|4|0|0|
|Mode_B|local_input|interval|6|174|62|4|0|0|
|Mode_B|local_input|interval|8|143|93|4|0|0|
|Mode_B|local_input|interval|10|137|99|4|0|0|
|Mode_B|local_input|nominal|5|234|2|1|3|0|
|Mode_B|local_input|nominal|6|232|4|1|3|0|
|Mode_B|local_input|nominal|8|229|7|1|3|0|
|Mode_B|local_input|nominal|10|218|18|4|0|0|
|Mode_B|sequence|interval|5|176|55|8|1|0|
|Mode_B|sequence|interval|6|173|58|8|1|0|
|Mode_B|sequence|interval|8|142|89|8|1|0|
|Mode_B|sequence|interval|10|136|95|8|1|0|
|Mode_B|sequence|nominal|5|229|2|1|8|0|
|Mode_B|sequence|nominal|6|227|4|1|8|0|
|Mode_B|sequence|nominal|8|224|7|1|8|0|
|Mode_B|sequence|nominal|10|216|15|7|2|0|

## 关键核对

- A5_LONG10_COLLISION_PROBE 800 ps 的 B1 预测进位 [840.83]，观测 [837.71]。名义最近间隔 8.55，区间最近间隔 4.55，观测 5.43 ps。
- TS07_LONG10_CARRY_DELAY1 800 ps 的 B1 预测进位 [842.63]，观测 [840.05]。名义最近间隔 10.35，区间最近间隔 6.35，观测 7.77 ps。
- TS07 的 1880 ps 窗口末次 J1 为 2055.71，预计就绪 2060.71，实测状态带建立 2052.03 ps。

## 最差偏差与漏报

- carry_peak 最大绝对偏差出现在 Mode_B 的 TS02_LONG10_LOCAL_HIGH_FIRST，Local A，COUNT 400.0 ps，位 1，预测减观测为 6.28 ps。
- data_peak 最大绝对偏差出现在 Mode_B 的 TS02_LONG10_LOCAL_HIGH_FIRST，Local A，COUNT 400.0 ps，位 0，预测减观测为 3.58 ps。
- J1_phase 最大绝对偏差出现在 Mode_B 的 TS02_LONG10_LOCAL_HIGH_FIRST，Local A，COUNT 400.0 ps，位 1，预测减观测为 6.42 ps。
- ready_minus_band 最大绝对偏差出现在 Mode_A 的 A5_LONG9_COLLISION_PROBE，Local A，COUNT 3010.0 ps，位 all，预测减观测为 14.6 ps。
- Mode_A local_input nominal 在 8 ps 下漏报 A5_LONG10_COLLISION_PROBE B 800.0、A5_LONG10_COLLISION_PROBE B 1520.0、A5_LONG10_COLLISION_PROBE B 2330.0。
- Mode_A sequence nominal 在 8 ps 下漏报 A5_LONG10_COLLISION_PROBE B 800.0、A5_LONG10_COLLISION_PROBE B 1160.0、A5_LONG10_COLLISION_PROBE B 1520.0、A5_LONG10_COLLISION_PROBE B 1880.0、A5_LONG10_COLLISION_PROBE B 2330.0、A5_LONG10_COLLISION_PROBE B 2690.0、A5_LONG10_COLLISION_PROBE B 3050.0、A5_LONG10_COLLISION_PROBE B 3410.0。
- Mode_A sequence interval 在 8 ps 下漏报 A5_LONG10_COLLISION_PROBE B 1880.0。
- Mode_B local_input nominal 在 8 ps 下漏报 A5_LONG10_COLLISION_PROBE B 800.0、A5_LONG10_COLLISION_PROBE B 1520.0、A5_LONG10_COLLISION_PROBE B 2330.0。
- Mode_B sequence nominal 在 8 ps 下漏报 A5_LONG10_COLLISION_PROBE B 800.0、A5_LONG10_COLLISION_PROBE B 1160.0、A5_LONG10_COLLISION_PROBE B 1520.0、A5_LONG10_COLLISION_PROBE B 1880.0、A5_LONG10_COLLISION_PROBE B 2330.0、A5_LONG10_COLLISION_PROBE B 2690.0、A5_LONG10_COLLISION_PROBE B 3050.0、A5_LONG10_COLLISION_PROBE B 3410.0。
- Mode_B sequence interval 在 8 ps 下漏报 A5_LONG10_COLLISION_PROBE B 1880.0。

## 数据边界

MODE A 的历史列时间属于输入。TS07 和 TS08 联合表为回代，其他相同输入族属于拓扑迁移。TS02 和 TS04 额外列延迟为显式外推。端点计数不一致或面积不符不计算单一峰误差。未探测和未配对原因见 UNSUPPORTED_CASES.csv。最差绝对偏差见 WORST.csv，逐例漏报见 MISSES.csv。所有风险均为待复核的筛查提示，不能取代电路验证。
