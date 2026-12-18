# H540 · 4×4 BVM、十位 T1 与 D²FF

复用 P32 运行 20261218_145017_XCCYS9 的网表、器件、四个公共控制源、负载和 180 路探针。输入提交 `ae079dd42832014b87341cc644dcfdab68d1b54b`。本次运行 `20261218_153923_MEqeYp`。

W=(15,15,15,15)，逐行写入全 1。X=(9,9,9,9)，仅 P3 和 P0 激活四行。激活时四个行源各 480 µA，同步 1/5/1 ps。空位平面保留源时槽及后续操作。四轮计数后的 T1 理论值为 [60,120,240,540]，三次 SHIFT 后依次为 120、240、480，理论 OUT 位为 B2、B3、B4、B9。末次输入前 480（0111100000）加 60，需人工逐段核对 C_B5～C_B8 与 T1_I_B6～T1_I_B9。

理论输出 B9→B0 为 `1000011100`。理论 SHIFT_SPILL 和 OVF_OUT 均为 0。physical_review=PENDING。

[输入登记](CASE_MANIFEST.json) · [写入](WRITE_INDEX.csv) · [13 个源事件及理论检查点](EVENT_INDEX.csv) · [探针映射](PROBE_MAP.csv) · [分组](PLOT_GROUPS.json)

[完整 CSV](results/20261218_153923_MEqeYp/raw.csv) · [本地离线 HTML 包](handoff/H540_20261218_153923_MEqeYp_html.zip) · [机械 QA](evidence/20261218_153923_MEqeYp/run_qa.json) · [每页大小与哈希](../STATE_PLOT_INDEX.csv)

| 本地页面 | 时间窗 ps | 原窗样点 | 绘图样点 | 轨道 | 源标记 | HTML 字节 |
|---|---|---:|---:|---:|---:|---:|
| [res_t1_state.html](results/20261218_153923_MEqeYp/plots_jdqvfm4m/res_t1_state.html) | [0,3800) | 379999 | 81505 | 10 | 13 | 18251804 |
| [res_d2ff_state.html](results/20261218_153923_MEqeYp/plots_jdqvfm4m/res_d2ff_state.html) | [0,3800) | 379999 | 57898 | 10 | 13 | 13071104 |
| [res_result_state.html](results/20261218_153923_MEqeYp/plots_jdqvfm4m/res_result_state.html) | [0,3800) | 379999 | 64361 | 10 | 13 | 14273501 |
| [res.html](results/20261218_153923_MEqeYp/plots_jdqvfm4m/res.html) | [3540,3660) | 12000 | 12000 | 11 | 1 | 3008719 |

在本目录执行 `bash run.sh --html` 会新建运行。以下命令只读本次快照重画指定页。

```bash
bash run.sh --html-only results/20261218_153923_MEqeYp --page res_t1_carry.html --page res_t1_input.html --time-start-ps 2750 --time-end-ps 3220
```

[全程状态图的采样和归档说明](../README.md)

## 执行记录补充

H540 的 JoSIM 命令执行期间，共用 run_full_state.sh 被修改以调整图标题。Bash 在管道返回后、保存 PIPESTATUS 前解析失败，外层脚本退出码为 2。[运行记录（路径已脱敏）](evidence/20261218_153923_MEqeYp/run.txt) 中的“仿真失败”为当时脚本的阶段标签。JoSIM 自身退出码未记录，按 UNKNOWN 保存。[控制台日志（公开副本已将本机路径替换为仓库标记）](evidence/20261218_153923_MEqeYp/driver_failure.log)与 [JoSIM 日志](evidence/20261218_153923_MEqeYp/josim.log) 保留在案。

未重复求解。按输入快照中的表头记录代码从已有 raw.csv 恢复 probe_manifest.csv。使用 e29f1f3d 的 --html-only 完成四图，重画退出码为 0。再次核对 379,999 个原始样点、181 列、源电流、输入哈希及图形数据。执行状态与证据检查分开登记。
