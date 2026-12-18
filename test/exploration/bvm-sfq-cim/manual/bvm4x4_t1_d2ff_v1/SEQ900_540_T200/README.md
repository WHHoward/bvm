# SEQ900_540_T200 · 900 → 540 连续两笔

参考 `85ca5ed0eecdb9b9e3a8b269d21d7a0954ae51e2`。输入提交 `f0294fff729986ac61bdd054a1072297f7e42104`，独立运行 `20261218_175131_bimwHH`。一次 JoSIM 瞬态，无重启。

[输入清单](CASE_MANIFEST.json) · [网表](deck.cir) · [刺激](stimulus.inc) · [权重写入](WRITE_INDEX.csv) · [26 个事件](EVENT_INDEX.csv) · [来源](SOURCE_MANIFEST.json) · [探针](PROBE_MAP.csv) · [绘图预设](PLOT_GROUPS.json)

继承 [M900_T200](../M900_T200/README.md) 的 747 JJ 网络与 [H540_T200](../H540_T200/README.md) 的第二笔输入。四行权重均为 15，清零和四次行写仅在启动时执行。四个 SE 行总源各为 480 µA、1/5/1 ps。四类公共控制源及脉冲形状不变。

| 笔次 | X（R0→R3） | SE 掩码（P3→P0） | 理论平面和 | 理论 COUNT 后 | 理论 SHIFT 后 | SAMPLE 源时刻 | 理论输出 B9→B0 |
|---|---|---|---|---|---|---|---|
| S1 | 15,15,15,15 | 1111/1111/1111/1111 | 60,60,60,60 | 60,180,420,900 | 120,360,840 | 2000 ps | 1110000100 |
| S2 | 9,9,9,9 | 1111/0000/0000/1111 | 60,0,0,60 | 60,120,240,540 | 120,240,480 | 3700 ps | 1000011100 |

第二笔首个 COUNT 紧接第一笔 SAMPLE 后 100 ps。无额外 reset、写入或偏置重启。2500、2900 ps 是静默 COUNT 槽，保留 READ 和 SHIFT。初始、两笔之间和最终检查窗分别为 [350,390)、[2060,2090)、[3760,3790) ps。每次 SAMPLE 单独登记理论结果。两次均预期 B2、B9 有效，分别核对 B7/B8、B3/B4 的变化。三层回空、BVM 权重保持以及 SHIFT_SPILL 和 OVF_OUT 均待人工判读。physical_review=PENDING。

[本地原始数据](results/20261218_175131_bimwHH/raw.csv) · [本地离线包](handoff/SEQ900_540_T200_20261218_175131_bimwHH_html.zip) · [运行命令](evidence/20261218_175131_bimwHH/run.txt) · [日志](evidence/20261218_175131_bimwHH/josim.log) · [QA](evidence/20261218_175131_bimwHH/run_qa.json) · [各页大小与精确纵轴范围](evidence/20261218_175131_bimwHH/HTML_INDEX.csv)

## 经典 stacked 图

每页按 B0→B9 排列。三类状态电流分别计算各自十路极值，输出共用两笔窗口内全部 OUT 和 SAMPLE 参考的联合极值。上下各留极差的 5%。不归一化。标线为理想源时刻。只省略十条状态电流同时严格恒定的平台内部点，保留首末和变化两侧样点。两张 OUT 保留窗口内全部样点。解压离线包后保留同目录 plotly.min.js。

| 页面 | 时窗 ps | 窗内样点 | 绘图样点 | 轨数 | 标记 | 纵轴范围（约） | 字节 |
|---|---|---:|---:|---:|---:|---|---:|
| [res_t1_state.html](results/20261218_175131_bimwHH/plots_mks82jag/res_t1_state.html) | [0,3800) | 379999 | 169221 | 10 | 26 | -40.6839 至 218.409 µA | 37796351 |
| [res_d2ff_state.html](results/20261218_175131_bimwHH/plots_mks82jag/res_d2ff_state.html) | [0,3800) | 379999 | 137521 | 10 | 26 | -22.2118 至 466.448 µA | 31007846 |
| [res_result_state.html](results/20261218_175131_bimwHH/plots_mks82jag/res_result_state.html) | [0,3800) | 379999 | 146645 | 10 | 26 | -22.4379 至 224.248 µA | 32556758 |
| [res_first.html](results/20261218_175131_bimwHH/plots_mks82jag/res_first.html) | [1940,2060) | 12000 | 12000 | 11 | 1 | -0.269804 至 1.36341 mV | 3087066 |
| [res_second.html](results/20261218_175131_bimwHH/plots_mks82jag/res_second.html) | [3640,3760) | 12000 | 12000 | 11 | 1 | -0.269804 至 1.36341 mV | 3064321 |

原始 CSV 共 379999 行数据、181 列，实存范围 0 至 3799.99 ps。间隔分布为 0.01 ps × 379997，0.02 ps × 1。未补点。

实际运行命令为 `bash run.sh --html`。在本目录从已有数据重画指定页可执行

```bash
bash run.sh --html-only results/20261218_175131_bimwHH --page res_first.html --page res_second.html
```
