# BVM-SFQ CIM 实验入口

初始与对照实验、后续阶段和 Drive 归档见 [实验索引](EXPERIMENT_INDEX.md)。本入口执行 E2 单列的单轮及连续多轮读取。E1、E3、E4 和 E5 通过各自目录管理定义与证据。

`USER_CASE.env` 可配置权重、输入、每级 sJTL 数量、写读起点、步长、终点和 probe profile。四位与级数从左到右对应 C0→C3。默认 sJTL 配置为 1211，1121 保留为备选。默认时序为 15 ps 写入、50 ps 读出、0.01 ps 步长及 100 ps 终点。写入和读出的 1/9/1 ps 边沿与保持以及 2 Ω 端接固定。该默认时序适用于单轮。

## 手动执行

1. 编辑 `USER_CASE.env`，或使用 `--config /path/case.env` 指定单独配置。
2. `./run.sh --dry-run` 查看网表、PWL 和探针。它不创建运行目录。
3. `./run.sh --prepare --attempt A01` 写入独立运行目录与冻结哈希。用 `./run.sh --check <RUN_ID>` 校验登记。提交已登记的输入后，用 `./run.sh --execute <RUN_ID>` 执行一次。已有输出时另建 attempt。
4. `raw.csv` 记录实际网格上的完整通道，`res.html` 默认绘制四路 QB 和 OUT。按需绘图可用仓库的 `scripts/josim-plot2.py`，精确列名见 `probe_manifest.csv`。

`STANDARD` 记录 SE、L_M2、QB、MERGE、sJTL BJ1 和 CB BJ2 相位，以及 OUT 和端接电流。`DEBUG` 保留相应电路的完整诊断表头。两种 profile 的采样均由 JoSIM 决定。

## 连续读取

单轮配置使用 `SELECTION`。多轮配置改用 `READ_INTERVAL_PS` 和逗号分隔的 `SELECTION_SEQUENCE`，并将 `STOP_PS` 设在最后一轮激励结束之后。各轮从 `FIRST_READ_PS` 起按间隔排布。WL 和 BL 只在起初执行一次写入，之后仅对选中的行施加 WL 和 SE 读脉冲，BL 保持静默。

多轮输入 `0000` 照常占用一个窗口，选中单元为空。每轮窗口从该轮起点到下一轮起点，末轮到 `STOP_PS`，均为左闭右开。起点、位串、选中单元和窗口随运行保存在 `read_windows.json`、运行 manifest 和 Drive 总 manifest 中。

## 批次归档

新的 Drive 批次采用 `RAW_ANALYSIS_ONLY`。使用 `python3 scripts/package_batch.py <批次目录>` 打包已完成的批次。ZIP 的精确清单为 `RAW_ANALYSIS_HANDOFF_MANIFEST.json` 及每组的 `raw.csv`、`probe_manifest.csv`、`manifest.json`。总 manifest 记录复现 commit、每组的仓库路径、实际配置、采样信息、raw 字节数与 SHA-256、探针端点和单位。CRC、逐成员哈希和整包 SHA-256 见 ZIP 外的 `PACKAGE_QA.json`，Drive 读回核验见归档回执。

网表、激励、冻结源、脚本、配置、日志、机械 QA 和索引由总 manifest 指定的 GitHub 提交定位。完整运行文件和 `res.html` 保存在本地。历史自包含 ZIP 使用各自原有回执和归档标识。

如超过 100 MiB，用 `--part <编号> --run-id <ID>` 指定本批一个分组，可重复提供 `--run-id`。提交时逐包登记成员范围、云端文件 ID、大小和校验值。 [归档规范](../../../docs/research/EXPERIMENT_WORKFLOW_V1.md)
