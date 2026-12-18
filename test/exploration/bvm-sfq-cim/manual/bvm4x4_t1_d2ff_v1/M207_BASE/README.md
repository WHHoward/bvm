# M207_BASE · R3

[对照用例 M207_T200](../M207_T200/README.md) · [实际输入](CASE_MANIFEST.json) · [写入](WRITE_INDEX.csv) · [13 个事件与理论值](EVENT_INDEX.csv) · [探针](PROBE_MAP.csv) · [执行记录](evidence/20261218_163221_dDldKt/run_qa.json)

W=[3, 6, 9, 12]，X=[10, 6, 9, 5]。权重按 R0→R3、行内 C0→C3（低位在前）。输入按 MSB 优先，SE 掩码按 R0→R3 为 1010 / 0101 / 1100 / 0011。

理论平面和为 [12, 18, 9, 21]，计数后为 [12, 42, 93, 207]，左移后为 [24, 84, 186]。理论结果 207，B9→B0 为 `0011001111`，理论有效 OUT 位为 [0, 1, 2, 3, 6, 7]。预计 OVF_OUT、SHIFT_SPILL 均无有效脉冲。physical_review=PENDING。

阵列列贡献按 C0→C3 记录，仅计阵列注入，不包含进位或 SHIFT 回填。

输入提交 `07137c102f81abf2b910f4506a89cdc93d18ff67`，运行 `20261218_163221_dDldKt`。[本地 raw.csv](results/20261218_163221_dDldKt/raw.csv) · [求解日志](evidence/20261218_163221_dDldKt/josim.log) · [压缩包校验](handoff/PACKAGE_QA.json)

本次未请求绘图。以下命令仅从本次快照重画，省略页面和窗口参数可按原时序预设生成四页。

在本用例目录中从原始数据重画指定页面。

```bash
bash run.sh --html-only results/20261218_163221_dDldKt --page res_t1_input.html --page res_t1_carry.html --time-start-ps 2750 --time-end-ps 3210
```

共 379999 个原始采样点、181 列，实际时刻 0～3799.99 ps。0.17～0.19 ps 有一次 0.02 ps 输出间隔，未插值。执行命令与状态见 [run.txt](evidence/20261218_163221_dDldKt/run.txt)，命令中的仓库绝对路径在公开副本中替换为 `<repo>`。
