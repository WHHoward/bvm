# E3 5JJ 共享 SE 工作电流裕量预注册

> This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

基准 HEAD 为 `8d5e7492cd2dc905753452b366352c14a7987b6e`。本批为 Exploration，实验风险为 NORMAL。授权范围为 [54 个固定工况](experiment.yaml)。原始 V9 5JJ、L2、C1、C2、C3 在 420 µA 和 460 µA 分别测试 W=0000、1000、1100、1110、1111，共 50 例。L2、C1、C2、C3 在 440 µA 各补 W=1100，共 4 例。矩阵对历史 440 µA P2 条件做去重。

- 直接复用五种已存在的冻结源，逐文件 SHA-256 核验。1×4 的 BVM、QB、JJ 模型、偏置、连接及 2 Ω 端接沿用 P2 网表。运行 ID 包含版本、SE 电流给定值及权重。
- WL/BL 独立写入，时刻为 15/16/25/26 ps，写 1 为 +100 µA，写 0 为 −100 µA。读阶段独立 WL/BL 源均给定为零。SE 源的时刻为 50/51/56/57 ps，边沿和保持为 1/5/1 ps。使用 `.tran 0.01p 100p`，从 0 ps 保存。
- 继续保留 74 个原有探针和时间列。逐列静态比对 signal、正负端点和单位。新探针清单将 role 中出现的实例名称与实际实例对齐。历史探针清单和既有 raw 原样保留。逐例保留四路 OUT 的 `res.html` 和四路 R_SE 的 `res_se_currents.html`。
- 机械 QA 核对输入、源哈希、求解器身份、退出码、警告、有限值、唯一表头、实际采样范围、raw 哈希及两份 HTML。数值容差沿历史平台，`I(I_SE_ROW)` 按实际存盘时刻与冻结 PWL 做逐点数值对照，绝对容差 1 nA。保留实际间隔。收敛、敏感性及电流边界评价留待独立科研分析。
- Drive 采用 `RAW_ANALYSIS_ONLY`。Git 保存复现输入与机械 QA，归档核验精确清单、CRC、逐成员与外层 ZIP SHA-256，并读回云端文件身份。
