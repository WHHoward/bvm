# 全局清零后的逐行选择性写 1

[CSV/ZIP 字节数、SHA-256 和运行索引](RW_RUNS.csv)。四组实际输入提交为 `05dfbd723de19ed259c11187f9dcdb0d4d0ac2bb`。每组 README 列出了四拍的目标矩阵、写入起止与静默区间，结果目录中有实际输入副本、raw.csv 及 10 份经典图。

| case / 写时序 | W（行内 C0→C3） | X（R0→R3） | 理论预期 | run ID / 本地结果 | 直接查看 |
|---|---|---|---|---|---|
| [RW_CHECKER_X1111_J1221](../RW_CHECKER_X1111_J1221/README.md) | 1010/0101/1010/0101 | 1111 | (2,2,2,2) | [20261211_140356_oTKMAd](../RW_CHECKER_X1111_J1221/results/20261211_140356_oTKMAd/) | [写入与激活](../RW_CHECKER_X1111_J1221/results/20261211_140356_oTKMAd/stimulus.html) · [16 格储流](../RW_CHECKER_X1111_J1221/results/20261211_140356_oTKMAd/weights.html) · [四列 OUT](../RW_CHECKER_X1111_J1221/results/20261211_140356_oTKMAd/res.html) |
| [RW_CHECKER_X0101_J1221](../RW_CHECKER_X0101_J1221/README.md) | 1010/0101/1010/0101 | 0101 | (0,2,0,2) | [20261211_140407_nqoFYj](../RW_CHECKER_X0101_J1221/results/20261211_140407_nqoFYj/) | [写入与激活](../RW_CHECKER_X0101_J1221/results/20261211_140407_nqoFYj/stimulus.html) · [16 格储流](../RW_CHECKER_X0101_J1221/results/20261211_140407_nqoFYj/weights.html) · [四列 OUT](../RW_CHECKER_X0101_J1221/results/20261211_140407_nqoFYj/res.html) |
| [RW_ALL1_X1111_J1221](../RW_ALL1_X1111_J1221/README.md) | 1111/1111/1111/1111 | 1111 | (4,4,4,4) | [20261211_140417_rav8R2](../RW_ALL1_X1111_J1221/results/20261211_140417_rav8R2/) | [写入与激活](../RW_ALL1_X1111_J1221/results/20261211_140417_rav8R2/stimulus.html) · [16 格储流](../RW_ALL1_X1111_J1221/results/20261211_140417_rav8R2/weights.html) · [四列 OUT](../RW_ALL1_X1111_J1221/results/20261211_140417_rav8R2/res.html) |
| [RW_STAIR_X1111_J1221](../RW_STAIR_X1111_J1221/README.md) | 1111/0111/0011/0001 | 1111 | (1,2,3,4) | [20261211_140432_0m9lM2](../RW_STAIR_X1111_J1221/results/20261211_140432_0m9lM2/) | [写入与激活](../RW_STAIR_X1111_J1221/results/20261211_140432_0m9lM2/stimulus.html) · [16 格储流](../RW_STAIR_X1111_J1221/results/20261211_140432_0m9lM2/weights.html) · [四列 OUT](../RW_STAIR_X1111_J1221/results/20261211_140432_0m9lM2/res.html) |

机械 QA：各组 34,999 个实存样点，0 至 349.99 ps，138 列。表头顺序、有限值、原生时间网格、输入哈希、实际源电流和各页所选数据均已核对。每包仅含对应 raw.csv，CRC 和解压 SHA-256 已核验。目标矩阵和预期输出留待人工判读。
