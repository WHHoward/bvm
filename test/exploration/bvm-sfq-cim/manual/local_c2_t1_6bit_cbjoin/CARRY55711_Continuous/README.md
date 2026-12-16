# CARRY55711 连续计算 · R1–R4

基准 d1fcad522b02dfa8bccece64bbe3d45a55db9ff3。实际求解输入提交 `0f80eef42b0ff1ca7861f851b2c4309db6461aa6`。每个工况仅执行一次完整瞬态求解，设置 .tran 0.01p 1280p。时钟从原 400 ps 起点按 200 ps 间隔发出五次触发。

每组在 15 ps 全局清零，65、115、165、215 ps 只装载一次各行。最后一次写入于 226 ps 结束。读取后每个时钟源上升、平台和下降时间为 1/2/1 ps，峰值 1.2 mV。输入位序为 R0→R3；每条被选行 SE 为 480 µA、1/5/1 ps。R2、R3、R4 第三轮四路 SE 静默，六个 T1 时钟源在 800 ps 同步触发。

| 轮次 | SE 时槽起点 ps | CLK_RAW 起点 ps | 观察窗 ps |
|---|---:|---:|---|
| 1 | 265 | 400 | [265,465) |
| 2 | 465 | 600 | [465,665) |
| 3 | 665 | 800 | [665,865) |
| 4 | 865 | 1000 | [865,1065) |
| 5 | 1065 | 1200 | [1065,1265) |

[1265,1280) ps 为收尾段。以上窗口仅用于定位连续波形。

| 工况与调度 | 目标 W（行内 C0→C3） | X 序列 | 理论 Y 序列 | run ID / 本地数据 | 入口 |
|---|---|---|---|---|---|
| [R1](R1/README.md) · [逐轮表](R1/read_schedule.csv) | 1111/1111/1111/1111 | 1111,1111,1111,1111,1111 | 60,60,60,60,60 | [20261216_112631_NazkEU](R1/results/20261216_112631_NazkEU/) | [控制](R1/results/20261216_112631_NazkEU/control.html) · [SUM](R1/results/20261216_112631_NazkEU/res.html) |
| [R2](R2/README.md) · [逐轮表](R2/read_schedule.csv) | 1111/1111/1111/1111 | 1111,1000,0000,0111,1111 | 60,15,0,45,60 | [20261216_112631_YvVkQk](R2/results/20261216_112631_YvVkQk/) | [控制](R2/results/20261216_112631_YvVkQk/control.html) · [SUM](R2/results/20261216_112631_YvVkQk/res.html) |
| [R3](R3/README.md) · [逐轮表](R3/read_schedule.csv) | 0001/0011/0111/1111 | 1111,1000,0000,0111,1111 | 49,8,0,41,49 | [20261216_112659_1VYUBF](R3/results/20261216_112659_1VYUBF/) | [控制](R3/results/20261216_112659_1VYUBF/control.html) · [SUM](R3/results/20261216_112659_1VYUBF/res.html) |
| [R4](R4/README.md) · [逐轮表](R4/read_schedule.csv) | 0111/1111/0001/0011 | 1111,1000,0000,0111,1111 | 49,14,0,35,49 | [20261216_112659_ioYbHy](R4/results/20261216_112659_ioYbHy/) | [控制](R4/results/20261216_112659_ioYbHy/control.html) · [SUM](R4/results/20261216_112659_ioYbHy/res.html) |

[每组输入身份、raw/ZIP 字节数及 SHA-256](RUN_INDEX.csv)，索引路径相对于 local_c2_t1_6bit_cbjoin。每组 raw.csv 保留求解器完整时间轴，六页本地 HTML 依次为 res、bvm_res、t1_in、carry、t1_merge、control。各组均以原始波形供独立科学判读。
