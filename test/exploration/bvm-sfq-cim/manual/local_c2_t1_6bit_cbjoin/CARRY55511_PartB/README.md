# Part B · 55511 同步读出时钟对照

Y49、Y60 各自复用同条件 400 ps 的完整历史输入，只平移六个读出时钟的 PWL 脉冲。
实际求解输入提交为 `daae8c1e23dce54661f6c3a0fddd0a1ba6a3b5e1`。六个 T1 的触发源同步，时钟波形为 1.2 mV、1/2/1 ps；仿真步长 0.01 ps，终点 480 ps。表中 Y 为理论登记。

| case | W（R0→R3，行内 C0→C3） | X | CLK_RAW ps | 理论 Y | 实际运行与数据 |
|---|---|---|---:|---:|---|
| [B_Y49_CLK360](B_Y49_CLK360/README.md) | 1111/0111/0011/0001 | 1111 | 360 | 49 | [20261211_175640_hijMxc](B_Y49_CLK360/results/20261211_175640_hijMxc/) · [六位 SUM](B_Y49_CLK360/results/20261211_175640_hijMxc/res.html) |
| [B_Y49_CLK350](B_Y49_CLK350/README.md) | 1111/0111/0011/0001 | 1111 | 350 | 49 | [20261211_175656_tunafH](B_Y49_CLK350/results/20261211_175656_tunafH/) · [六位 SUM](B_Y49_CLK350/results/20261211_175656_tunafH/res.html) |
| [B_Y49_CLK340](B_Y49_CLK340/README.md) | 1111/0111/0011/0001 | 1111 | 340 | 49 | [20261211_175656_jvHeEr](B_Y49_CLK340/results/20261211_175656_jvHeEr/) · [六位 SUM](B_Y49_CLK340/results/20261211_175656_jvHeEr/res.html) |
| [B_Y60_CLK360](B_Y60_CLK360/README.md) | 1111/1111/1111/1111 | 1111 | 360 | 60 | [20261211_175708_ul96kf](B_Y60_CLK360/results/20261211_175708_ul96kf/) · [六位 SUM](B_Y60_CLK360/results/20261211_175708_ul96kf/res.html) |
| [B_Y60_CLK350](B_Y60_CLK350/README.md) | 1111/1111/1111/1111 | 1111 | 350 | 60 | [20261211_175708_4QDEV5](B_Y60_CLK350/results/20261211_175708_4QDEV5/) · [六位 SUM](B_Y60_CLK350/results/20261211_175708_4QDEV5/res.html) |
| [B_Y60_CLK340](B_Y60_CLK340/README.md) | 1111/1111/1111/1111 | 1111 | 340 | 60 | [20261211_175721_KLFpk2](B_Y60_CLK340/results/20261211_175721_KLFpk2/) · [六位 SUM](B_Y60_CLK340/results/20261211_175721_KLFpk2/res.html) |

[逐运行 CSV、ZIP 大小和 SHA-256](RUN_INDEX.csv)。每个 ZIP 唯一成员为 raw.csv。原始文件和六份经典图在表内各自的本地运行目录。
