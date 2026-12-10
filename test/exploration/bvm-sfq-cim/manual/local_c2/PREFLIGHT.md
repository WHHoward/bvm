# C2 Local C0 观测复现

This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

本批为 NORMAL。仓库基底为 793aaf6da075c854bfc460c82cd0921e2d63791c。仅 DIAG、U1 各一次；条件分别来自 C2_LOCAL4X4_DIAG_A01 和 C2_LOCAL4X4_U1_A01。预检比较实际 .tran、所有元件行、stimulus.inc、五份 include 的字节与每条观测的端点。两个 case 共用本轮 84 条信号定义，回放旧 raw 预览时使用其原有列。记录经典图实际打开和缩放，随后运行。以 raw 表头、有限值、原生时间网格及 16 格储流、4 列输出的逐样点差值验收。功能判读留给用户与阿序。
