# H540_T200 · R3

[对照用例 H540](../H540/README.md) · [实际输入](CASE_MANIFEST.json) · [写入](WRITE_INDEX.csv) · [13 个事件与理论值](EVENT_INDEX.csv) · [探针](PROBE_MAP.csv) · [执行记录](evidence/20261218_163341_AoovLF/run_qa.json)

W=[15, 15, 15, 15]，X=[9, 9, 9, 9]。权重按 R0→R3、行内 C0→C3（低位在前）。输入按 MSB 优先，SE 掩码按 R0→R3 为 1111 / 0000 / 0000 / 1111。

理论平面和为 [60, 0, 0, 60]，计数后为 [60, 120, 240, 540]，左移后为 [120, 240, 480]。理论结果 540，B9→B0 为 `1000011100`，理论有效 OUT 位为 [2, 3, 4, 9]。预计 OVF_OUT、SHIFT_SPILL 均无有效脉冲。physical_review=PENDING。

对照 H540 运行 20261218_153923_MEqeYp。原始包装器退出码 2、JoSIM 退出码 UNKNOWN 继续保留。重点复核 480 + 60 时的 C_B5～C_B8、T1_I_B6～B9 和 B5～B9 存储状态。

输入提交 `07137c102f81abf2b910f4506a89cdc93d18ff67`，运行 `20261218_163341_AoovLF`。[本地 raw.csv](results/20261218_163341_AoovLF/raw.csv) · [求解日志](evidence/20261218_163341_AoovLF/josim.log) · [压缩包校验](handoff/PACKAGE_QA.json)

[下载本地离线 HTML 包](handoff/H540_T200_20261218_163341_AoovLF_html.zip)，解压后保留同目录 plotly.min.js。

| 页面 | 窗口 ps | 窗内原始行 | 绘图行 | 轨道 | 事件 | HTML 字节 |
|---|---|---:|---:|---:|---:|---:|
| [res_t1_state.html](results/20261218_163341_AoovLF/plots_r40ax0f5/res_t1_state.html) | [0,2100) | 209998 | 81503 | 10 | 13 | 18274136 |
| [res_d2ff_state.html](results/20261218_163341_AoovLF/plots_r40ax0f5/res_d2ff_state.html) | [0,2100) | 209998 | 57898 | 10 | 13 | 13100906 |
| [res_result_state.html](results/20261218_163341_AoovLF/plots_r40ax0f5/res_result_state.html) | [0,2100) | 209998 | 64281 | 10 | 13 | 14288738 |
| [res.html](results/20261218_163341_AoovLF/plots_r40ax0f5/res.html) | [1940,2060) | 12000 | 12000 | 11 | 1 | 3086329 |

在本用例目录中从原始数据重画指定页面。

```bash
bash run.sh --html-only results/20261218_163341_AoovLF --page res_t1_input.html --page res_t1_carry.html --time-start-ps 1550 --time-end-ps 1810
```

共 209998 个原始采样点、181 列，实际时刻 0～2099.98 ps。0.17～0.19 ps 有一次 0.02 ps 输出间隔，未插值。执行命令与状态见 [run.txt](evidence/20261218_163341_AoovLF/run.txt)，命令中的仓库绝对路径在公开副本中替换为 `<repo>`。
