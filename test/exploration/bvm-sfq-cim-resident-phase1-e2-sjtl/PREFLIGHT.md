# E2 sJTL 数量对照预注册

> This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

基准 HEAD 为 `91e5e03ae107bf7739f67c3e107a771a4412a22e`。研究级别为 Exploration，实验风险级别为 NORMAL。上一轮 Phase 1 的 W1111_X1110 与 W1111_X1111 两个 A01 提供网表、激励、探针和冻结源，原 CSV 仅校验哈希。其身份见 [SOURCE_MANIFEST.json](SOURCE_MANIFEST.json)。

## 本轮求解范围

- [1,2,1,1]、[1,1,2,1]、[1,2,2,1]、[1,2,2,2] 各测 W1111_X1110 和 W1111_X1111，读起点 110 ps，`.tran 0.01p 200p`。
- [1,1,1,1]、W1111_X1111 两个基线，分别为 200 ps 读起点与 `.tran 0.01p 400p`、110 ps 读起点与 `.tran 0.01p 200p`。200 ps 基线的激励文件与上一轮相同。上一轮 0.1 ps 求解保留为历史引用。
- 数字依次对应 C0→C3，和位串左到右顺序一致。增加 sJTL 的级改为 `MERGE_i → XSJTL_i → SJTL_MID_i → XSJTL_i_S2 → LINK_i → XCB_i`。原 CB 两端、BVM 和 QB 连接、2 Ω 端接及全部冻结子电路参数保持原样。V9 D3 的实例数配置从模板核验。
- 写起点 50 ps。写入 WL/BL 和选中读出 WL/SE 的源幅为 +100 µA，沿用 1 ps 上升、9 ps 保持、1 ps 下降。未选读出和读出期间 BL 静默。短版读激励的起落沿分别由 200/201/210/211 ps 等量平移至 110/111/120/121 ps。静默尾点对应登记的仿真终点。
- [experiment.yaml](experiment.yaml) 登记 10 个 A01。实际网表、激励和配置快照按运行保存，在分析前由 [preflight.json](analysis/preflight.json) 固定哈希。JoSIM 使用上一轮的 v2.7.2837d13 二进制及原默认相位求解模式。

## 原始证据与机械检查

原有 98 个探针按原顺序保存。新增实例记录 L1／L2 电流、输入节点 SJTL_MID 电压和 BJ1 电压／相位，其输出节点电压沿用 V(LINK_i)。扩展级的原 XSJTL_i L2 电流正向端点更新至中间节点。各运行的 probe_manifest.csv 给出方向和单位，原始相位为 rad。每个 `res.html` 使用经典 stacked/dark，包含四路 QB 电流、四路 MERGE 电压及 OUT 电压，全量使用对应原始时间样本。

- CSV 校验退出码、警告、有限值、表头、严格单调、记录网格、哈希不变和样本完整性。保存从 0 ps 起，末个预期样本为 STOP−0.01 ps。网格容差 0.2 fs。允许 V9 0.01 ps 已记录的 0.17→0.19 ps 单处间隔并逐次登记。HTML 校验九条声明通道、单位、哈希和对照读窗样本。对照容差为相对 1e-12、绝对 1e-18。
- 末段覆盖检查使用存盘网格。参考窗为读出前 20 ps，末段窗为 STOP 前 20 ps，均左闭右开。末段要求每个已测 V 通道的绝对值 ≤10 µV、每个已测 I 通道对该通道读前参考均值的绝对偏差 ≤1 µA。登记 V(OUT) 的末段幅度和读开始后最后一次超过 10 µV 的存储采样时刻。限值是本轮机械记录口径。超限记 `COVERAGE_UNCONFIRMED`，保留波形与差值，按原矩阵结束。检查结论限于已记录信号、采样点和时间窗。
- 各运行产生独立 raw.csv、run.log、manifest 和单页 HTML。原始数据无重采样、插值或缩放。事件计数、物理功能、收敛和敏感性均不在本轮检查范围。
