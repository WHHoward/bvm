# SEQ900_0_T200 · 900 → 0 连续两笔

参考 `c7788cea45bd5956013bdefbbeaaf209da491008`。输入提交 `02b43cd5d3f51071c913ac6b71ad50a5e19ba269`，独立运行 `20261218_184122_1CBheS`。一次 JoSIM 瞬态，无重启。

[输入清单](CASE_MANIFEST.json) · [网表](deck.cir) · [刺激](stimulus.inc) · [权重写入](WRITE_INDEX.csv) · [26 个事件](EVENT_INDEX.csv) · [来源](SOURCE_MANIFEST.json) · [探针](PROBE_MAP.csv) · [绘图预设](PLOT_GROUPS.json)

继承 [SEQ900_540_T200](../SEQ900_540_T200/README.md) 实际运行 20261218_175131_bimwHH 的 747 JJ 网络、权重和第一笔输入。四条 SE 行源各去掉 2100 和 3300 ps 的脉冲，其他电气刺激保持原样。四行权重均为 15，清零和四次行写仅在启动时执行。第一笔四个 SE 行总源各为 480 µA、1/5/1 ps。四类公共控制源及脉冲形状不变。

| 笔次 | X（R0→R3） | SE 掩码（P3→P0） | 理论平面和 | 理论 COUNT 后 | 理论 SHIFT 后 | SAMPLE 源时刻 | 理论输出 B9→B0 |
|---|---|---|---|---|---|---|---|
| S1 | 15,15,15,15 | 1111/1111/1111/1111 | 60,60,60,60 | 60,180,420,900 | 120,360,840 | 2000 ps | 1110000100 |
| S2 | 0,0,0,0 | 0000/0000/0000/0000 | 0,0,0,0 | 0,0,0,0 | 0,0,0 | 3700 ps | 0000000000 |

第二笔首个 COUNT 在第一笔 SAMPLE 后 100 ps。没有额外 reset、写入或偏置重启。2100、2500、2900、3300 ps 都是静默 COUNT 槽，保留全部 READ、SHIFT、DONE、SAMPLE。初始、两笔之间和最终检查窗分别为 [350,390)、[2060,2090)、[3760,3790) ps。第二次 SAMPLE 明确登记为有效结果 0，预期十路 OUT 均无有效数据脉冲。空态存储电流、受控瞬态保留原值。

理论序列 [900,0]。第一笔预期有效位 B2、B7、B8、B9。每列两笔合计预期阵列贡献 16。每笔预期控制接收为 READ 40、SHIFT 30、DONE 10、SAMPLE 10，共 90 次。SHIFT_SPILL 与 OVF_OUT 均预期无有效溢出。实际判读字段留空，physical_review=PENDING。

[本地原始数据](results/20261218_184122_1CBheS/raw.csv) · [本地离线包](handoff/SEQ900_0_T200_20261218_184122_1CBheS_html.zip) · [运行命令](evidence/20261218_184122_1CBheS/run.txt) · [日志](evidence/20261218_184122_1CBheS/josim.log) · [QA](evidence/20261218_184122_1CBheS/run_qa.json) · [各页大小与精确纵轴范围](evidence/20261218_184122_1CBheS/HTML_INDEX.csv)

## 经典 stacked 图

每页按 B0→B9 排列。三类状态电流分别计算各自十路极值，输出共用两笔窗口内全部 OUT 和 SAMPLE 参考的联合极值。上下各留极差的 5%。不归一化。标线为理想源时刻。只省略十条状态电流同时严格恒定的平台内部点，保留首末和变化两侧样点。两张 OUT 保留窗口内全部样点。解压离线包后保留同目录 plotly.min.js。

| 页面 | 时窗 ps | 窗内样点 | 绘图样点 | 轨数 | 标记 | 纵轴范围（约） | 字节 |
|---|---|---:|---:|---:|---:|---|---:|
| [res_t1_state.html](results/20261218_184122_1CBheS/plots_47vo4qy1/res_t1_state.html) | [0,3800) | 379999 | 140633 | 10 | 26 | -40.6839 至 218.409 µA | 31412332 |
| [res_d2ff_state.html](results/20261218_184122_1CBheS/plots_47vo4qy1/res_d2ff_state.html) | [0,3800) | 379999 | 107129 | 10 | 26 | -22.2118 至 466.448 µA | 24181027 |
| [res_result_state.html](results/20261218_184122_1CBheS/plots_47vo4qy1/res_result_state.html) | [0,3800) | 379999 | 118882 | 10 | 26 | -22.4379 至 224.248 µA | 26420564 |
| [res_first.html](results/20261218_184122_1CBheS/plots_47vo4qy1/res_first.html) | [1940,2060) | 12000 | 12000 | 11 | 1 | -0.269804 至 1.36341 mV | 3087062 |
| [res_second.html](results/20261218_184122_1CBheS/plots_47vo4qy1/res_second.html) | [3640,3760) | 12000 | 12000 | 11 | 1 | -0.269804 至 1.36341 mV | 3047613 |

原始 CSV 共 379999 行数据、181 列，实存范围 0 至 3799.99 ps。间隔分布为 0.01 ps × 379997，0.02 ps × 1。未补点。

实际运行命令为 `bash run.sh --html`。在本目录从已有数据重画指定页可执行

```bash
bash run.sh --html-only results/20261218_184122_1CBheS --page res_first.html --page res_second.html
```
