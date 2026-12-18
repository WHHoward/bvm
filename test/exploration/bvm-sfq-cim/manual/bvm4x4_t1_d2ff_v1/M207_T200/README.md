# M207_T200 · R3

[对照用例 M207_BASE](../M207_BASE/README.md) · [实际输入](CASE_MANIFEST.json) · [写入](WRITE_INDEX.csv) · [13 个事件与理论值](EVENT_INDEX.csv) · [探针](PROBE_MAP.csv) · [执行记录](evidence/20261218_163437_jCOfvu/run_qa.json)

W=[3, 6, 9, 12]，X=[10, 6, 9, 5]。权重按 R0→R3、行内 C0→C3（低位在前）。输入按 MSB 优先，SE 掩码按 R0→R3 为 1010 / 0101 / 1100 / 0011。

理论平面和为 [12, 18, 9, 21]，计数后为 [12, 42, 93, 207]，左移后为 [24, 84, 186]。理论结果 207，B9→B0 为 `0011001111`，理论有效 OUT 位为 [0, 1, 2, 3, 6, 7]。预计 OVF_OUT、SHIFT_SPILL 均无有效脉冲。physical_review=PENDING。

阵列列贡献按 C0→C3 记录，仅计阵列注入，不包含进位或 SHIFT 回填。

输入提交 `07137c102f81abf2b910f4506a89cdc93d18ff67`，运行 `20261218_163437_jCOfvu`。[本地 raw.csv](results/20261218_163437_jCOfvu/raw.csv) · [求解日志](evidence/20261218_163437_jCOfvu/josim.log) · [压缩包校验](handoff/PACKAGE_QA.json)

[下载本地离线 HTML 包](handoff/M207_T200_20261218_163437_jCOfvu_html.zip)，解压后保留同目录 plotly.min.js。

| 页面 | 窗口 ps | 窗内原始行 | 绘图行 | 轨道 | 事件 | HTML 字节 |
|---|---|---:|---:|---:|---:|---:|
| [res_t1_state.html](results/20261218_163437_jCOfvu/plots_x8l7bksl/res_t1_state.html) | [0,2100) | 209998 | 89445 | 10 | 13 | 20052940 |
| [res_d2ff_state.html](results/20261218_163437_jCOfvu/plots_x8l7bksl/res_d2ff_state.html) | [0,2100) | 209998 | 63319 | 10 | 13 | 14329860 |
| [res_result_state.html](results/20261218_163437_jCOfvu/plots_x8l7bksl/res_result_state.html) | [0,2100) | 209998 | 66664 | 10 | 13 | 14825532 |
| [res.html](results/20261218_163437_jCOfvu/plots_x8l7bksl/res.html) | [1940,2060) | 12000 | 12000 | 11 | 1 | 3095504 |

在本用例目录中从原始数据重画指定页面。

```bash
bash run.sh --html-only results/20261218_163437_jCOfvu --page res_t1_input.html --page res_t1_carry.html --time-start-ps 1550 --time-end-ps 1810
```

共 209998 个原始采样点、181 列，实际时刻 0～2099.98 ps。0.17～0.19 ps 有一次 0.02 ps 输出间隔，未插值。执行命令与状态见 [run.txt](evidence/20261218_163437_jCOfvu/run.txt)，命令中的仓库绝对路径在公开副本中替换为 `<repo>`。
