# D60 · 4×4 BVM、十位 T1 与 D²FF

复用 P32 运行 20261218_145017_XCCYS9 的网表、器件、四个公共控制源、负载和 180 路探针。输入提交 `ae079dd42832014b87341cc644dcfdab68d1b54b`。本次运行 `20261218_153744_31u1FX`。

W=(15,15,15,15)，逐行写入全 1。X=(1,1,1,1)，仅 P0 激活四行。激活时四个行源各 480 µA，同步 1/5/1 ps。空位平面保留源时槽及后续操作。四轮计数后的 T1 理论值为 [0,0,0,60]，三次 SHIFT 后均为 0，理论 OUT 位为 B2、B3、B4、B5。

理论输出 B9→B0 为 `0000111100`。理论 SHIFT_SPILL 和 OVF_OUT 均为 0。physical_review=PENDING。

[输入登记](CASE_MANIFEST.json) · [写入](WRITE_INDEX.csv) · [13 个源事件及理论检查点](EVENT_INDEX.csv) · [探针映射](PROBE_MAP.csv) · [分组](PLOT_GROUPS.json)

[完整 CSV](results/20261218_153744_31u1FX/raw.csv) · [本地离线 HTML 包](handoff/D60_20261218_153744_31u1FX_classic_html.zip) · [机械 QA](evidence/20261218_153744_31u1FX/redraw_qa.json) · [每页大小与哈希](../STATE_PLOT_INDEX.csv)

| 本地页面 | 时间窗 ps | 原窗样点 | 绘图样点 | 轨道 | 源标记 | HTML 字节 |
|---|---|---:|---:|---:|---:|---:|
| [res_t1_state.html](results/20261218_153744_31u1FX/plots_ysankr1z/res_t1_state.html) | [0,3800) | 379999 | 64289 | 10 | 13 | 14400660 |
| [res_d2ff_state.html](results/20261218_153744_31u1FX/plots_ysankr1z/res_d2ff_state.html) | [0,3800) | 379999 | 39742 | 10 | 13 | 9013310 |
| [res_result_state.html](results/20261218_153744_31u1FX/plots_ysankr1z/res_result_state.html) | [0,3800) | 379999 | 47878 | 10 | 13 | 10612467 |
| [res.html](results/20261218_153744_31u1FX/plots_ysankr1z/res.html) | [3540,3660) | 12000 | 12000 | 11 | 1 | 3008512 |

在本目录执行 `bash run.sh --html` 会新建运行。以下命令只读本次快照重画指定页。

```bash
bash run.sh --html-only results/20261218_153744_31u1FX --page res_t1_carry.html --page res_t1_input.html --time-start-ps 2750 --time-end-ps 3220
```

[全程状态图的采样和归档说明](../README.md)

首次求解和绘图退出码均为 0。为避免纵向事件标签与标题重叠，使用 e29f1f3d 的 --html-only 在独立目录重画。上表链接到最终排版，派生 CSV 及全部轨迹数据与首版一致。首版日志和记录保留。
