# E3 C2 2×4 共享 WL／BL 选择写入

[预注册及参考运行](PREFLIGHT.md) · [网表来源、PWL 和参考 raw SHA](experiment.yaml) · [八组运行与本地图入口](RESULT_BRIEF.md) · [逐事件时间表](EVENT_INDEX.csv)

本批可在统一平台的 run.sh 使用本目录 configs/ 的一个配置进行静态预演。原始数据采用 RAW_ANALYSIS_ONLY，归档的复现提交定位本批全部冻结输入与描述表。Drive 回执私有保存。

存储状态参考使用 C2 独立写线的 [W0000](../../../runs/E3_SHARED1X4_5JJ_C2_P2_SE460_W0000_A01/manifest.json) 与 [W1111](../../../runs/E3_SHARED1X4_5JJ_C2_P2_SE460_W1111_A01/manifest.json)。L_M2 的正向为内部节点 2→3，原始哈希见实验定义。共享写线下的实际逻辑状态待审阅。

## 归档核验

RAW_ANALYSIS_ONLY 四包均已云端读回核验。私有文件 ID 和位置保存在本地回执中。

| 分包 | 工况 | 字节数 | SHA-256 |
| --- | --- | ---: | --- |
| part01 | S00, W01, W00 | 72,750,207 | 4758674c72a872f356b531cf77b1926bfa30f6d87e84230197442aa118f7ead3 |
| part02 | S11, W10, W11 | 74,100,716 | 7187c40f8c5651a5d1f87dd033e9d6424ee7b745a5f8ccb11d0319616ececff3 |
| part03 | P_PLUS | 85,125,037 | c822515c8e803406f1200796c1a80db80abc3f83b1faaf504bca21b1b3b6e0e3 |
| part04 | P_MINUS | 85,118,295 | 195d568f6d5c46d5841477b88102aa07cee34abcd31219457c5745aa619347bb |
