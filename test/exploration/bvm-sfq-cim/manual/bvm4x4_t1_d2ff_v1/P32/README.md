# P32 · 真实 4×4 C2 阵列与十位 T1 / D²FF / 结果 DFF

[电路及 747 JJ 计数](../README.md) · [网表](deck.cir) · [激励](stimulus.inc) · [写入](WRITE_INDEX.csv) · [13 个事件及理论检查点](EVENT_INDEX.csv) · [180 个探针](PROBE_MAP.csv) · [绘图配置](PLOT_GROUPS.json)

从仓库根进入本目录，下列两条 bash 命令按需单独使用。第一条启动一次新求解并生成默认四图。第二条只从原运行重画指定页，示例同时指定两页。

```bash
cd test/exploration/bvm-sfq-cim/manual/bvm4x4_t1_d2ff_v1/P32
bash run.sh --html
bash run.sh --html-only results/20261218_145017_XCCYS9 --page res_t1_input.html --page res_t1_carry.html --time-start-ps 2750 --time-end-ps 3220
```

单独 `bash run.sh` 只求解。脚本拷贝当前输入再运行，重画读取所选结果目录内的配置、事件与探针。省略 --page 仅生成默认四图。--page 可重复指定，显式时间覆盖各页预设，区间单位 ps，左闭右开。`res_array_output.html` 包含 SE 和末级 CB 前的 LINK_3_C0～C3。每次绘图均新建 plots_*，离线查看时将 plotly.min.js 留在同一目录。

## 计划与观察窗

W=(1,2,4,8)，X=(8,4,2,1)。权重行码按 C0→C3 低位在前，四行依次为 1000、0100、0010、0001。位平面输入按 R0→R3。15 ps 全局清零，65、115、165、215 ps 逐行写入。WL/BL 总源为 −400/+400 µA，1/9/1 ps，226 ps 起为零。初始权重与三层后端空态观察窗为 [350,390) ps。每次仅一行 SE 总源激活，480 µA，1/5/1 ps。

| 位平面 | SE 源起点 ps | 行向量 | 理论部分和 | 理论累计 | 后续控制源起点 ps |
|---|---:|---|---:|---:|---|
| P3 | 400 | 1000 | 1 | 1 | READ 800，SHIFT 1000 |
| P2 | 1200 | 0100 | 2 | 4 | READ 1600，SHIFT 1800 |
| P1 | 2000 | 0010 | 4 | 12 | READ 2400，SHIFT 2600 |
| P0 | 2800 | 0001 | 8 | 32 | READ 3200，DONE 3400，SAMPLE 3600 |

理论 Y=32，B9→B0 为 0000100000，预期只有 OUT_B5 产生一枚有效数据脉冲。以上均为数学期望。实际信号按 B0→B9 显示。源标线只反映源触发。D²FF.L7、T1.L9 和结果 DFF.L3 分别保留原始电流，不采用统一阈值。P32 理论非零最高位为 B5，不覆盖新增高位的有效进位。未评价全十位功能、时序裕度或频率。

## 首次运行

输入提交 `e935c6ce156d881ca4eea377a5a489b67db6d0c3`。运行 `20261218_145017_XCCYS9`。JoSIM 以 0.01 ps 步长及记录间隔运行至 3800 ps，FIR 关闭。CSV 为 379,999 个原始数据行，181 列，时间 0 至 3799.99 ps。0.17 至 0.19 ps 间有一次 0.02 ps 间隔，原样保留。求解与绘图退出码均为 0。首轮机械检查通过，physical_review=PENDING。

[本地 raw.csv](results/20261218_145017_XCCYS9/raw.csv) · [求解日志](evidence/20261218_145017_XCCYS9/josim.log) · [运行与图校验](evidence/20261218_145017_XCCYS9/run_qa.json) · [压缩包校验](handoff/PACKAGE_QA.json)

| 本地图 | 绝对时间窗 ps | 轨道 | 每轨样本 |
|---|---|---:|---:|
| [输出与 SAMPLE_RESULT_B0](results/20261218_145017_XCCYS9/plots_93e5lh71/res.html) | [3540,3660) | 11 | 12,000 |
| [T1 存储](results/20261218_145017_XCCYS9/plots_93e5lh71/res_t1_state.html) | [3140,3260) | 10 | 12,000 |
| [D²FF 存储](results/20261218_145017_XCCYS9/plots_93e5lh71/res_d2ff_state.html) | [3140,3460) | 10 | 32,000 |
| [结果 DFF 存储](results/20261218_145017_XCCYS9/plots_93e5lh71/res_result_state.html) | [3340,3660) | 10 | 32,000 |

窗口仅用于定位，实际转存、接收时刻、是否完整覆盖及初始状态由人工依据全程原始波形复核。每轨时间与数值已和原始采样换算核对。四页在 Chrome 中离线打开，检查了轨道数、联动缩放和还原。归档目录为 BVM_Backages/BVM_SFQ_CIM/E5_Accumulation/BVM4x4_T1_D2FF_v1，ZIP 仅含 raw.csv。
