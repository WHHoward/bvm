# BVM-SFQ CIM 实验入口

初始与对照实验、后续阶段和 Drive 归档见 [实验索引](EXPERIMENT_INDEX.md)。本入口执行 E2 单列单读。E1、E3、E4 和 E5 通过各自目录管理定义与证据。

`USER_CASE.env` 可配置权重、输入、每级 sJTL 数量、写读起点、步长、终点和 probe profile。四位与级数从左到右对应 C0→C3。默认配置为 15 ps 写入、50 ps 读出、0.01 ps 步长及 100 ps 终点。写入和读出的 1/9/1 ps 边沿与保持以及 2 Ω 端接固定。该默认时序适用于单轮。

## 手动执行

1. 编辑 `USER_CASE.env`，或使用 `--config /path/case.env` 指定单独配置。
2. `./run.sh --dry-run` 查看网表、PWL 和探针。它不创建运行目录。
3. `./run.sh --prepare --attempt A01` 写入独立运行目录与冻结哈希。用 `./run.sh --check <RUN_ID>` 校验登记。提交已登记的输入后，用 `./run.sh --execute <RUN_ID>` 执行一次。已有输出时另建 attempt。
4. `raw.csv` 记录实际网格上的完整通道，`res.html` 默认绘制四路 QB 和 OUT。按需绘图可用仓库的 `scripts/josim-plot2.py`，精确列名见 `probe_manifest.csv`。

`STANDARD` 记录 SE、L_M2、QB、MERGE、sJTL BJ1 和 CB BJ2 相位，以及 OUT 和端接电流。`DEBUG` 保留相应电路的完整诊断表头。两种 profile 的采样均由 JoSIM 决定。

交付批次时使用 `python3 scripts/package_batch.py <批次目录>`。工具以登记的运行矩阵打包，验证 ZIP 后在批次的 `handoff/` 生成 detached QA。若超过 100 MiB，用 `--part <编号> --run-id <ID>` 选择一组登记运行，可重复提供 `--run-id`。每份归档包含该分组的输入、完整 raw、图、日志和重放依赖。已发布 ZIP 保留其独立文件名与 SHA-256。Drive 验证后保留回执，清理临时本地 ZIP。
