# RW_CHECKER_SEQ5_T50_J1221

目标 W（R0→R3、行内 C0→C3）为 1010/0101/1010/0101。一次瞬态运行涵盖一次装载和五个读槽。15 ps 真实全局清零，65、115、165、215 ps 逐行选择性写 1；WL/BL 每条激活总线 ±400 µA、1/9/1 ps。最后一次写脉冲在 226 ps 结束，之后 WL/BL 保持零。

读槽起点依次为 265、315、365、415、465 ps，X 依次为 1111, 0101, 1010, 0000, 1111（R0→R3）。选中行各 480 µA，1/5/1 ps。源在脉冲之间回零；[515,550) ps 是收尾观察段。[调度表](read_schedule.csv) 中 expected_C0…C3 为理论预期，pulse_end_ps 留空表示无脉冲。观察槽均为左闭右开；tail 行仅用于定位。全程 .tran 0.01p 550p。

从仓库根目录进入本 case 后运行：
```bash
cd test/exploration/bvm-sfq-cim/manual/local_c2/RW_CHECKER_SEQ5_T50_J1221
bash run.sh --html
```

仅求解用 `bash run.sh`；仅重画用 `bash run.sh --html-only results/RUN`，替换 RUN 为实际结果目录名。编辑 stimulus.inc 修改实际激励；更改读取排程时同步编辑 read_schedule.csv。连接、探针和瞬态设置在 deck.cir，器件在 sources_work/。每次求解保存独立的输入及调度快照。

本次 [运行目录](results/20261211_144027_CQfwfU/) · [QB 输入与输出](results/20261211_144027_CQfwfU/qb_input_output.html) · [C1 来源](results/20261211_144027_CQfwfU/bvm_sources_C1.html) · [C1 路径](results/20261211_144027_CQfwfU/local_path_C1.html) · [列输出](results/20261211_144027_CQfwfU/res.html) · [输入及校验](evidence/20261211_144027_CQfwfU/run_qa.json)。
