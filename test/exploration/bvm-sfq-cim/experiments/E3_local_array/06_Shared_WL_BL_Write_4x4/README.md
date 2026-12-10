# C2 4×4 共享写线与按行读取

[配置与冻结源 SHA-256](experiment.yaml) · [逐事件位图、选通分类和时间窗](EVENT_INDEX.csv) · [预检](PREFLIGHT.md) · [运行与数值表](RESULT_BRIEF.md)

位图依次为 R0 至 R3，每行从 C0 至 C3。表中 expected_rows 是激励定义的预期值。初始化及每次写后、各行读前后都记录 16 格 L_M2 窗均值。写、读和观察窗的 JM1/JM2 同时记录净相位变化及最大值减最小值。每个 100 ps 读窗覆盖全部 16 个 OUT 和 16 个 QB BJ3。R0C0 额外记录 JS1、JS2、B_SE 相位及 SE、SL 支路电流的有符号极值和绝对峰值。

所有窗为左闭右开，积分仅覆盖窗内实际样点，以原始时间戳作梯形积分。相位单位由 rad 除以 2π 得 turn，电压积分采用 JoSIM 的 Φ₀ 常数。相邻事件各自有编号，便于区分两次同址同值写入。阶段结束时由用户与阿序判读。

[逐运行 ZIP、原始数据字节数及 SHA-256](PACKAGE_INDEX.csv) · [包内逐文件 SHA-256](MEMBER_SHA256.csv)

每个数据包对应一次运行，包含完整 raw、实际网表与激励、冻结 include、运行配置、日志、探针和逐窗数值。小型批次索引单独归档。基底提交与冻结身份见 experiment.yaml，求解前提交见 analysis/provenance.json。私有回执保存在本地。
