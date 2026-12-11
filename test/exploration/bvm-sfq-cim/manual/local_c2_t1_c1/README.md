# 完整 C2 Local → C1 T1，第一批单次读取

保留完整 4×4 共享阵列和四条 J1221 Local 链。C0/C2/C3 各接 2 Ω；OUT_C1 直接连接唯一 XT1_C1.I。三个偏置电压源在 0–10 ps 从 0 上升至 1.8 mV 后保持。单次触发电压源经串联 2 Ω、dcsfq2、jtl2 到 CLK。SUM 沿用历史两级 jtl2 再接 12 Ω 的缓冲接法；CARRY 的独立两级 jtl2 与 12 Ω 观察负载是本轮新增接法。

权重目标全 1。15 ps 全局清零，65/115/165/215 ps 分别写 R0/R1/R2/R3，每条激活的 WL/BL 幅值 ±400 µA、1/9/1 ps。单次行 SE 读槽为 265–272 ps；触发电压源为 315–319 ps、1.2 mV、1/2/1 ps。查看实际到达请用 V(CLK_C1)。所有页面保留全程样本；读前 245–260 ps 可查看 I(L9)、T1 各结相位、数据和 S/C 引脚。

[源身份及模型引用](SOURCE_MANIFEST.json) · [68 路实际探针的端点与用途](PROBE_MAP.csv)。刺激页含实际总源和时钟触发，res.html 含各列及缓冲输出，t1_c1.html 包含原始与缓冲后 S/C、实际 CLK 和 T1 内部状态，local_path_c1.html 包含 C1 四个单元的 QB BJ1/BJ3、末级 CB 双相位与 OUT_C1；bvmc0～3 按列展示四格 L_M2。各 case 的 README 提供可复制命令。
