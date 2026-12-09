# E1.05.02 C1/C2 单 BVM SE-only 对照预注册

> This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

基准 HEAD 为 `d6d33d7427c427b068ae05933743c7ade94d3616`。本批为 Exploration，实验风险为 NORMAL。授权仅覆盖 [16 个固定工况](experiment.yaml)。C1、C2 各测 100、105、115、130 µA，分别写 W=0 和 W=1。8 个匹配的原始 V9 5JJ 对照引用既有 A01。

- C1 与 C2 直接复用 E3 联合优化已冻结的源。参数顺序为 B_SE area、R_BSE（Ω）、R_SE（Ω）、L_PSE（pH），C1 为 1.2/15/20/5，C2 为 1.0/5/20/5。逐文件核验源哈希。单 BVM→QB、独立理想 SE 源、JJ 模型、QB 偏置及 2 Ω 端接与原始单元参考保持一致。
- WL/BL 写 0 和写 1 分别使用 −100 µA 和 +100 µA，PWL 时刻为 15/16/25/26 ps。读阶段 WL/BL 源为零。SE 读脉冲的 PWL 时刻为 50/51/56/57 ps，边沿及保持为 1/5/1 ps。以 `.tran 0.01p 100p` 原样保存。
- 复用 32 路 `SE_SOURCE` 探针和原顺序，包括 `I(I_SE_0)`（0→SE_0）及 `V(SE_0)`（相对地）。逐工况核对对应参考的电路、实际 PWL、探针端点、方向、单位及绘图清单。保留本地 classic HTML 与完整 raw。
- 机械 QA 检查冻结输入、求解身份和退出码、警告、表头、有限值、实际时间网格、原始文件与图的哈希。`I(I_SE_0)` 按实际存盘点核对冻结 PWL，绝对容差 1 nA。收敛和敏感性为 UNKNOWN。功能、能耗和机制比较留待独立科研分析。
- 采用 `RAW_ANALYSIS_ONLY`，校验 ZIP 精确清单、CRC、成员及总 SHA-256 和云端读回。原始 V9 参考由原独立归档定位。
