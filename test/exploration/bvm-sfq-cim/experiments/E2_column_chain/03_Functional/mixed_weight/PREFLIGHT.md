# E2 单列混合权重预注册

> This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

基准 HEAD 为 `df5f115b827436ad8fbeb8cf95b755a6bda368b5`。研究级别为 Exploration，实验风险为 NORMAL。本批严格执行 [实验定义](experiment.yaml) 中登记的 16 例。用户认可的 1211 为本批默认配置，1121 保留为备选。本批无额外工况。

- 位串和 sJTL 数量从左到右对应 C0→C3。冻结子电路、MERGE/sJTL/CB 连线、偏置及 2 Ω 端接沿用 1211。逐例静态比对历史 1211 有效网表、源哈希、STANDARD 探针及端点。
- 每例写入一次，时刻为 15/16/25/26 ps。WL 与 BL 在写 0 时取 −100 µA、写 1 时取 +100 µA。读出时刻为 50/51/60/61 ps，选中行 WL/SE 为 +100 µA，未选行及读期间 BL 静默。边沿与保持均沿用 1/9/1 ps。
- 使用冻结 JoSIM 二进制和 `.tran 0.01p 100p`，保存起始为 0 ps。每例使用 STANDARD 27 个探针，保留 solver 原始 raw，P 值以 rad 保存。运行目录 `preflight.json` 冻结网表、激励、探针、配置与冻结源哈希。每例生成一个 classic stacked/dark 的 `res.html`，覆盖四路 QB 输出和 OUT 的全部存储样本。
- 机械 QA 检查固定输入、求解器版本和哈希、退出码与警告、表头和探针顺序、有限值、时间单调和实际存盘网格、raw/图的哈希。存盘容差 0.2 fs，HTML 对照容差相对 1e-12、绝对 1e-18。按已有口径记录 0.17→0.19 ps 的存盘间隔及末段描述字段。参考窗 [40,50) ps、末段窗 [90,100) ps，10 µV 仅为已存样点标记。收敛与敏感性均为 UNKNOWN。
- 用户在本轮单独指定 `RAW_ANALYSIS_ONLY`，覆盖实验合同 §XV、§XVIII 和工作流 §12 中 CIM Drive 归档完整 ZIP 及 ZIP 归入 Git 的默认设置。GitHub 提交保存完整复现文件和各级 QA，Drive ZIP 仅含总 manifest 以及每例的 `raw.csv`、`probe_manifest.csv`、`manifest.json`。脱离 ZIP 的 PACKAGE_QA 复核精确清单、CRC、每个成员的 SHA-256、Git 复现提交及云端文件。历史归档原样保留。
