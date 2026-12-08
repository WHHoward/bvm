# BVM-SFQ CIM 第一阶段预注册

> This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

基准 HEAD 为 `60de8af6567bea245e978835f1c79142991ef453`。研究分级为 Exploration，实验风险级为 NORMAL。`experiment.yaml` 登记 15 次独立求解。各 A01 目录的 `config.snapshot.json`、`deck.cir`、`stimulus.inc`、`probe_manifest.csv` 与 `analysis/preflight.json` 共同冻结输入。

- E1 采用一对 BVM→QB 和 2 Ω 输出端接。BVM 的 SL 直接接 QB IN，沿用阵列的直连接口。端接值取自旧 4×4 compact 平台的终端模式。E1 最终输出即 QB 的端接节点。
- E2 各级为 BVM→QB→汇集节点→sJTL→CB。前级 CB OUT 和本级 QB OUT 接至同一汇集节点。级 0 到级 3 各使用一段 sJTL。末级 CB 输出接至 2 Ω 端接，沿用旧 4×4 compact 平台的负载。数据链路实例仅包括 BVM、QB、sJTL 和 CB。
- E1 和 E2 都使用 `bvm_cell_0923.cir`，对应单元刺激参考的 R_SE 接口。当前 V9 模板使用带 B_SE/R_BSE 的 BVM 变体。QB、sJTL、CB 和 JJ 模型字节与当前 V9 冻结源一致。E2 使用独立的 WL、BL、SE 输入端，四位从左到右映射 C0→C1→C2→C3。该顺序同时是 CB 传输方向。
- 写入脉冲在 50 ps 开始，沿用 `CLOSED_N4_1111/stimulus.inc` 的 ±100 µA WL/BL、1 ps 上升、9 ps 保持、1 ps 下降。读窗口由 200 ps 开始，每 200 ps 一个槽，相同槽内被选择的行同步施加 +100 µA WL/SE。未选行静默，读出期间 BL 静默。各运行只写一次。每个窗口以源激励为参考，采用左闭右开区间，最后一槽结束即仿真终点。
- JoSIM 步长 0.1 ps，保存从 0 ps 开始。步长沿用 `CLOSED_N4_1111/actual_deck.cir`。E1 与 E2-03 终点 1800 ps，其余 E2 终点 400 ps。沿用子电路内的偏置参数。收敛和敏感性均为 UNKNOWN。
- 静态检查核验已登记输入、端口拓扑、PWL、include、探针目标/端点与求解器身份。运行后的机械检查覆盖退出码、警告、表头、有限值、时间单调性、采样间隔和终点、哈希链及 HTML 值对照。CSV 网格以已存时间为准，数值容差为 2 fs（包含端点量化）；HTML spot-check 使用 Python 数值比较，relative tolerance 1e-12，absolute tolerance 1e-18。记录显示和原始单位，保留原始相位为 rad。积分、事件识别、物理判定均未注册。
- 每次求解写入自己的 `runs/<condition>_A01/raw.csv` 和 `run.log`。用户指定的可视化使用原始时间和所列核心通道，生成一个 classic stacked/dark 的 `res.html`，随云端 ZIP 交付。Git 保存配置、索引和哈希回执。本批 raw/HTML 与 ZIP 放入 Google Drive，采用用户指定的归档策略。

## 存盘网格检查修订

E1-01 首次机械检查报告间隔超限。比对 `CLOSED_N4_1111/raw.csv` 后，确认同样的 0.1 ps 配置在 14.7→14.9 ps 处已有相同间隔。检查器登记这一确切区间，要求其余间隔符合 0.1 ps，并检查首尾时间及总行数。每个 manifest 保留实际区间和行数；raw 原样保存。E1-01 保留初次 QA 记录，用既有 raw 重新检查。网表、求解命令和矩阵采用预注册版本。
