# A2_W05_Y49 · CARRY55811

W=0001/0011/0111/1111（R0→R3，行内 C0→C3），X=1111，理论 Y=49（B5→B0 为 110001）。B1～B5 各支路 sJTL 总数为 5、5、8、1、1。B2→B3 从 C_B2 串接至 CARRY_MID_B3，再接原 XCB_CARRY_B3。265 ps 选行读出，400 ps 六个时钟源同步触发，0.01 ps 步长、480 ps 结束。

[父工况及输入哈希](CASE_MANIFEST.json) · [完整探针映射](PROBE_MAP.csv)。本目录可直接编辑 deck.cir、stimulus.inc 和 sources_work/。执行 `bash run.sh --html` 生成独立结果，或用 `bash run.sh --html-only results/RUN` 重画六页经典图。

[本次运行 20261216_104813_crtwbG](results/20261216_104813_crtwbG/) · [输入及机械 QA](evidence/20261216_104813_crtwbG/run_qa.json) · [ZIP 校验](handoff/PACKAGE_QA.json)
