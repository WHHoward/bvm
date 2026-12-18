# M900_T200 · 四个位平面全选

继承 [H540_T200](../H540_T200/README.md) 的运行 20261218_163341_AoovLF。基底 `ee22166cf739c73d398b5ebf890325407db23f5d`。实际输入提交 `24aa7e36bf30c32288368f3476170064594f4e46`，运行 `20261218_171212_OPHSmU`。

[网表](deck.cir) · [激励](stimulus.inc) · [权重写入](WRITE_INDEX.csv) · [源时刻、理论状态和检查窗](EVENT_INDEX.csv) · [输入哈希](CASE_MANIFEST.json) · [依赖来源](SOURCE_MANIFEST.json) · [探针](PROBE_MAP.csv)

W 和 X 按 R0→R3 均为 (15,15,15,15)，行码按 C0→C3。写入一次，清零和四次行写入与模板相同。仅在每条 SE 行源补入 800 和 1200 ps 两个脉冲。P3→P0 均为 1111，四条行源各 480 µA、1/5/1 ps。COUNT 间隔 400 ps，COUNT 到 READ 为 200 ps。初态检查窗 [350,390) ps，后续窗口各为下次源触发或终点前 40 至 10 ps。

理论列贡献均为 (4,4,4,4)，各平面增量 60。COUNT 后理论值 60、180、420、900，SHIFT 后为 120、360、840。理论结果 B9→B0 为 1110000100，预期 OUT_B2、B7、B8、B9 各一次，SHIFT_SPILL 和 OVF_OUT 均为零。900 为该无符号点积的最大值，未确定最坏进位时序。physical_review=PENDING。

复核定位可使用 1400 ps READ、1500 ps SHIFT 附近的 L7、Q_SHIFT_B7/B8 及 T1_I_B8/B9。1800、1900、2000 ps 分别是最终 READ、DONE、SAMPLE 源起点。实测字段留空。

[本地原始 CSV](results/20261218_171212_OPHSmU/raw.csv) · [离线四图与 JS](handoff/M900_T200_20261218_171212_OPHSmU_html.zip) · [运行命令](evidence/20261218_171212_OPHSmU/run.txt) · [日志](evidence/20261218_171212_OPHSmU/josim.log) · [机械 QA](evidence/20261218_171212_OPHSmU/run_qa.json) · [归档校验](handoff/PACKAGE_QA.json)

三个退出码均为 0。原始 CSV 共 209998 个采样点、181 列，范围 0 至 2099.98 ps，时间严格递增，无非有限值。相邻间隔按 ps 统计为 {'0.01': 209996, '0.02': 1}，未补点。状态图只合并十路全等的平台内部行，已按 float64 位模式逐点还原核对。

| 页面 | 时间窗 ps | 原窗行数 | 绘图行数 | 轨数 | 标记 | 字节 |
|---|---|---:|---:|---:|---:|---:|
| [res_t1_state.html](results/20261218_171212_OPHSmU/plots_v0soiwgg/res_t1_state.html) | [0,2100) | 209998 | 108744 | 10 | 13 | 24326324 |
| [res_d2ff_state.html](results/20261218_171212_OPHSmU/plots_v0soiwgg/res_d2ff_state.html) | [0,2100) | 209998 | 82743 | 10 | 13 | 18667704 |
| [res_result_state.html](results/20261218_171212_OPHSmU/plots_v0soiwgg/res_result_state.html) | [0,2100) | 209998 | 87029 | 10 | 13 | 19344526 |
| [res.html](results/20261218_171212_OPHSmU/plots_v0soiwgg/res.html) | [1940,2060) | 12000 | 12000 | 11 | 1 | 3086349 |

本次命令为 `bash run.sh --html`。在本目录仅从已有 CSV 重画指定窗口可执行

```bash
bash run.sh --html-only results/20261218_171212_OPHSmU --page res_d2ff_shift.html --page res_t1_input.html --time-start-ps 1360 --time-end-ps 1600
```
