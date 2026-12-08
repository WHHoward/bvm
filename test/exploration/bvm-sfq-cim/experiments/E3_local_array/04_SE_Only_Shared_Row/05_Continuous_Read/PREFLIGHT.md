# E3 共享 SE 多轮实验预注册

> This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

基准 HEAD 为 `f817a7216f28baf8fac585f0710d6d14ae0dda40`。本批为 Exploration，实验风险为 NORMAL。授权范围见 [逐工况定义](experiment.yaml)。原始 V9 5JJ、C1、C2 和不变的 QB、JJ 模型逐文件校验 SHA-256。四个独立 QB 各以 2 Ω 端接，WL/BL 保持独立写入，共享 SE 源按 440 或 460 µA 给定。

- WL/BL 写入使用 ±100 µA、1/9/1 ps，读取期间 WL/BL 源为零。SE 读脉冲为 1/5/1 ps。JoSIM 采用 0.01 ps 步长，从 0 ps 开始保留完整原始数据。
- 保留历史 74 路信号及其顺序。每格增加 B_JM1、B_JM2 的电压与相位，L_M1、L_M3、R_S、L_S3 的电流，共新增 32 路。每路的端点由实际网表独立核对，电流按器件第一端至第二端的方向登记，相位单位为 rad。
- 逐例冻结完整 PWL、写读时间表、探针清单、实际网表及源哈希。每个 A01 只有一条 .tran。两份本地 HTML 分别显示四路 OUT 与四路 R_SE，均覆盖全部存盘样本。
- 机械 QA 检查退出码、警告、有限值、唯一表头、时间单调、实际范围、事件覆盖、raw 与 HTML 哈希。源电流在实际存盘点按冻结 PWL 核对，沿用 1 nA 绝对容差。标注实际非等距区段。保留描述性末段记录。事件计数及物理判定未登记，收敛与敏感性为 UNKNOWN。
- Drive 使用 `RAW_ANALYSIS_ONLY`。核对 ZIP 清单、CRC、逐文件和 ZIP SHA-256，记录云端文件读回及复现提交。

本批为 A 共 30 次。五种权重分别覆盖三个版本与两个电流。写入起点 15 ps，每例一次。8 个时隙从 50 ps 起、间隔 50 ps，序列 01110110。施加 SE 的时刻为 100、150、200、300、350 ps。STOP 为 450 ps。
