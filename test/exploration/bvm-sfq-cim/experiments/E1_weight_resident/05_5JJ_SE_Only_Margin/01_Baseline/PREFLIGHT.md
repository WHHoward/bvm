# 原始 V9 5JJ 单元 SE-only 读取裕量
> This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

仅复用冻结 V9 5JJ 和原始 QB、JJ 模型、偏置及 2 Ω 端接；SE 网络保持 1.0 / 15 Ω / 20 Ω / 0.5 pH。独立 WL/BL 写，±100 µA，1/9/1 ps；读取时 WL/BL 静默。SE 90、95、100、105、110、115、120、125、130 µA，保持 5/7/9 ps，升降各 1 ps；各测试 W=0/1。写、读分别起始于 15、50 ps；步长 0.01 ps，结束 100 ps。

保留 30 路原始 E1 探针，追加 I(I_SE_0)（0→SE_0）及 V(SE_0)（相对地）。两组历史物理匹配的 100 µA / 9 ps 对照不含新增探针，因此不能替代本批。矩阵、实际 PWL、源哈希及运行 ID 见 experiment.yaml；保留原始时间网格和现有可视化。只做机械验收和 RAW_ANALYSIS_ONLY 归档，不判位或计算能耗。
