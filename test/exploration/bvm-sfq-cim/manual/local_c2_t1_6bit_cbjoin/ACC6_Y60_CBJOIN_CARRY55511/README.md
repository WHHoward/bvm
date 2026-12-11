# ACC6_Y60_CBJOIN_CARRY55511

从 51111 实际运行 20261211_170832_Md46a7 继承。B1→B5 的 Carry 支路 sJTL 总数为 5、5、5、1、1。B2、B3 各增加四级，每条支路的最后一级输出仍是 CARRY_MID_B2 或 CARRY_MID_B3，经原进位 CB 后与本列末级 CB 在本级 T1.I 汇合。[实际链路、理论登记和输入哈希](CASE_MANIFEST.json) · [探针映射](PROBE_MAP.csv)

W=1111/1111/1111/1111，X=1111。15 ps 清零，65/115/165/215 ps 逐行写 1，265 ps 四行各施加 480 µA 读脉冲，400 ps 六个 T1 时钟源同步触发，480 ps 结束。B0→B5 理论输入数为 4、6、7、7、3、1，理论 Carry 数为 2、3、3、3、1、0；理论 SUM 按 B5→B0 为 111100（60）。

在本目录修改 deck.cir、stimulus.inc 或 sources_work/ 后运行 `bash run.sh --html`；已有数据用 `bash run.sh --html-only results/RUN` 重画。默认图沿用 res、bvm_res、t1_in、carry、t1_merge、control 六页。新增 BJ1 相位在 raw.csv。

[本次 raw 和本地 HTML](results/20261211_172240_xHPtM5/) · [六位 SUM](results/20261211_172240_xHPtM5/res.html) · [运行校验和原始数据 SHA-256](evidence/20261211_172240_xHPtM5/run_qa.json)
