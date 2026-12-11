# ACC6_Y60_CBJOIN_CARRY51111

W=1111/1111/1111/1111，输入 X=1111。B1–B5 进位支路的 sJTL 总数为 5,1,1,1,1。B1 逐级连接见下表，CARRY_MID_B1 为最后一级 sJTL 输出和 XCB_CARRY_B1 输入。B1 的列末 CB 与进位 CB 在 T1_I_B1 汇合。其它连接、源和完整激励沿用原 Y60 网表。

| B1 级 | 实例 | 输入 | 输出 |
|---:|---|---|---|
| 1 | XSJTL_CARRY_B1 | C_B0 | CARRY_B1_LINK_1 |
| 2 | XSJTL_CARRY_B1_S2 | CARRY_B1_LINK_1 | CARRY_B1_LINK_2 |
| 3 | XSJTL_CARRY_B1_S3 | CARRY_B1_LINK_2 | CARRY_B1_LINK_3 |
| 4 | XSJTL_CARRY_B1_S4 | CARRY_B1_LINK_3 | CARRY_B1_LINK_4 |
| 5 | XSJTL_CARRY_B1_S5 | CARRY_B1_LINK_4 | CARRY_MID_B1 |

15 ps 清零，65/115/165/215 ps 逐行写入，265 ps 四行同时 SE-only 读（每行 480 µA，1/5/1 ps）。六个 T1 时钟源在 400 ps 触发，.tran 0.01p 480p。新增级的 BJ1 相位均在 CSV，默认页面沿用原六页。

| 位 | 理论 Local 数据数 | 理论总输入 | 理论 Carry | 理论 SUM |
|---|---:|---:|---:|---:|
| B0 | 4 | 4 | 2 | 0 |
| B1 | 4 | 6 | 3 | 0 |
| B2 | 4 | 7 | 3 | 1 |
| B3 | 4 | 7 | 3 | 1 |
| B4 | 0 | 3 | 1 | 1 |
| B5 | 0 | 1 | 0 | 1 |

登记预期 B5→B0 为 111100（60）。在本目录编辑 deck.cir、stimulus.inc 或 sources_work/ 后执行：
```bash
bash run.sh --html
```
每次输入与输出写入独立 results/ 目录。只重画命令为 `bash run.sh --html-only results/RUN`。

[本次结果 20261211_170832_Md46a7](results/20261211_170832_Md46a7/) · [各级相位的探针映射](PROBE_MAP.csv) · [输入及归档 SHA-256](evidence/20261211_170832_Md46a7/run_qa.json)
