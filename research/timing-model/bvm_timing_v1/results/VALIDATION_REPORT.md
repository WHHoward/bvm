# 电路时序 V1 · 候选标定与历史验证

基准 b40add4a。所有时间单位为 ps。Bias 为预测减观测，残差表反向。replay 是同集回代，conditional 只隔离接收、进位和误差参数，strict 还隔离阵列查找表。不以失效标签选取时间或参数。不判定物理安全。

## 主要结果

同集回代的两种模式都匹配 665 个 Carry 峰，候选降低了平均偏差，但 TS08 Local A 3820 ps 的最差误差变大。V1 自主预测用经验间隔包络时，236 个本窗一致记录中有 56 个被标记，原始 V0 逐跳预算为 93 个。回放模式对应 54 和 46 个，提示数上升。

严格按 LONG10 训练后向 LONG9 迁移，经验到达区间覆盖率约 60.4%。反向有 13 个 COUNT 不支持，包括 A5 LONG10 1520 ps。不能将支持子集中的零漏报解释为全部已知偏差均能在独立验证中被识别。

TS07 1880 ps 的关键父链为 8 跳，Mode B 末次 J1 为 2052.50 ps，就绪估计为 2057.50 ps。U2 最晚上界为 2063.71 ps。固定预算及经验包络的 READ 提示更少，但这不保证区间足够保守。

## 同样本比较

| fold | mode | kind | V0_n | V1_n | common | V0_bias | V1_bias | V0_mae | V1_mae | V0_max_abs | V1_max_abs |
|---|---|---|---|---|---|---|---|---|---|---|---|
| conditional_LONG10_to_LONG9 | A | Carry | 378 | 378 | 378 | 2.7721 | 1.4049 | 2.7997 | 1.634 | 5.98 | 5.61 |
| conditional_LONG10_to_LONG9 | A | Data | 1010 | 1010 | 1010 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| conditional_LONG10_to_LONG9 | A | J1 | 1012 | 1012 | 1012 | 1.6271 | 0.9178 | 1.8814 | 1.3535 | 6.18 | 5.65 |
| conditional_LONG10_to_LONG9 | A | Ready_vs_band | 110 | 110 | 110 | 7.2453 | 6.0915 | 7.4458 | 6.3078 | 14.6 | 14.25 |
| conditional_LONG10_to_LONG9 | B | Carry | 378 | 378 | 378 | 2.9103 | 1.5431 | 2.9371 | 1.6772 | 5.98 | 5.62 |
| conditional_LONG10_to_LONG9 | B | Data | 1010 | 1010 | 1010 | 0.0309 | 0.0309 | 0.2079 | 0.2079 | 1.74 | 1.74 |
| conditional_LONG10_to_LONG9 | B | J1 | 1012 | 1012 | 1012 | 1.6562 | 0.9468 | 1.9341 | 1.373 | 6.18 | 5.66 |
| conditional_LONG10_to_LONG9 | B | Ready_vs_band | 110 | 110 | 110 | 7.2071 | 5.9822 | 7.4078 | 6.1987 | 14.56 | 14.21 |
| conditional_LONG9_to_LONG10 | A | Carry | 287 | 287 | 287 | 2.3433 | -0.9374 | 2.3458 | 1.2157 | 4.47 | 3.455 |
| conditional_LONG9_to_LONG10 | A | Data | 755 | 755 | 755 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| conditional_LONG9_to_LONG10 | A | J1 | 736 | 736 | 736 | 1.3335 | -0.9238 | 1.6002 | 1.2094 | 4.69 | 4.065 |
| conditional_LONG9_to_LONG10 | A | Ready_vs_band | 80 | 80 | 80 | 7.497 | 4.1081 | 7.497 | 4.1081 | 11.91 | 8.94 |
| conditional_LONG9_to_LONG10 | B | Carry | 287 | 287 | 287 | 2.5759 | -0.7048 | 2.5963 | 1.2116 | 6.28 | 4.12 |
| conditional_LONG9_to_LONG10 | B | Data | 755 | 755 | 755 | -0.0189 | -0.0189 | 0.4909 | 0.4909 | 3.58 | 3.58 |
| conditional_LONG9_to_LONG10 | B | J1 | 736 | 736 | 736 | 1.4309 | -0.8264 | 1.8198 | 1.2572 | 6.42 | 4.135 |
| conditional_LONG9_to_LONG10 | B | Ready_vs_band | 80 | 80 | 80 | 7.6617 | 4.2747 | 7.6617 | 4.3019 | 12.275 | 9.305 |
| replay | A | Carry | 665 | 665 | 665 | 2.587 | -0.4944 | 2.6038 | 1.1833 | 5.98 | 7.93 |
| replay | A | Data | 1765 | 1765 | 1765 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| replay | A | J1 | 1748 | 1748 | 1748 | 1.5035 | -0.6033 | 1.763 | 1.1431 | 6.18 | 7.97 |
| replay | A | Ready_vs_band | 190 | 190 | 190 | 7.3513 | 4.1825 | 7.4674 | 4.3548 | 14.6 | 14.22 |
| replay | B | Carry | 665 | 665 | 665 | 2.766 | -0.3155 | 2.79 | 1.2042 | 6.28 | 7.94 |
| replay | B | Data | 1765 | 1765 | 1765 | 0.0096 | 0.0096 | 0.329 | 0.329 | 3.58 | 3.58 |
| replay | B | J1 | 1748 | 1748 | 1748 | 1.5613 | -0.5454 | 1.886 | 1.1692 | 6.42 | 7.98 |
| replay | B | Ready_vs_band | 190 | 190 | 190 | 7.3985 | 4.2306 | 7.5147 | 4.4104 | 14.56 | 14.23 |
| strict_LONG10_to_LONG9 | B | Carry | 202 | 202 | 202 | 2.6726 | 1.33 | 2.7382 | 1.8739 | 5.99 | 5.62 |
| strict_LONG10_to_LONG9 | B | Data | 586 | 586 | 586 | 0.0627 | 0.0627 | 0.633 | 0.633 | 2.59 | 2.59 |
| strict_LONG10_to_LONG9 | B | J1 | 551 | 551 | 551 | 1.6301 | 0.9427 | 1.8506 | 1.4551 | 6.19 | 5.66 |
| strict_LONG10_to_LONG9 | B | Ready_vs_band | 65 | 65 | 65 | 6.6146 | 5.6529 | 6.9543 | 6.0194 | 12.3 | 11.91 |
| strict_LONG9_to_LONG10 | B | Carry | 249 | 249 | 249 | 2.4973 | -0.7861 | 2.5082 | 1.3009 | 5.64 | 3.585 |
| strict_LONG9_to_LONG10 | B | Data | 650 | 650 | 650 | -0.0802 | -0.0802 | 0.566 | 0.566 | 2.59 | 2.59 |
| strict_LONG9_to_LONG10 | B | J1 | 637 | 637 | 637 | 1.3632 | -0.8936 | 1.7872 | 1.3112 | 5.84 | 4.055 |
| strict_LONG9_to_LONG10 | B | Ready_vs_band | 67 | 67 | 67 | 7.8409 | 4.441 | 7.8409 | 4.441 | 12.28 | 9.31 |

## 上游与本地有符号误差

| version | bit | n | upstream | local | total |
|---|---|---|---|---|---|
| V0 | 0 | 139 | 0.0 | 2.892 | 2.892 |
| V0 | 1 | 220 | 0.6447 | 1.7787 | 2.4234 |
| V0 | 2 | 284 | 1.0028 | 1.5459 | 2.5487 |
| V1 | 0 | 139 | 0.0 | 0.002 | 0.002 |
| V1 | 1 | 220 | -0.0384 | -0.6317 | -0.6701 |
| V1 | 2 | 284 | -0.1779 | -0.4385 | -0.6163 |

这里的 bit 是源位。表中只统计可按父事件和触发顺序对齐的子集。CB 输入到下一位 CB 输入已经包含接收和进位。

## Carry 区间与迁移

| fold | policy | n | coverage | mean_width | fallbacks |
|---|---|---|---|---|---|
| conditional_LONG10_to_LONG9 | nominal | 378 | 0 | 0.0 | 0 |
| conditional_LONG10_to_LONG9 | U0 | 378 | 1 | 15.9894 | 0 |
| conditional_LONG10_to_LONG9 | U1 | 378 | 0.9365 | 8.0 | 0 |
| conditional_LONG10_to_LONG9 | U2 | 378 | 0.8942 | 4.3567 | 0 |
| conditional_LONG9_to_LONG10 | nominal | 287 | 0 | 0.0 | 0 |
| conditional_LONG9_to_LONG10 | U0 | 287 | 1 | 16.23 | 0 |
| conditional_LONG9_to_LONG10 | U1 | 287 | 0.9965 | 8.0 | 0 |
| conditional_LONG9_to_LONG10 | U2 | 287 | 0.8641 | 5.4299 | 0 |
| replay | nominal | 665 | 0 | 0.0 | 0 |
| replay | U0 | 665 | 1 | 16.0932 | 0 |
| replay | U1 | 665 | 0.9985 | 8.0 | 0 |
| replay | U2 | 665 | 1 | 6.0632 | 0 |
| strict_LONG10_to_LONG9 | nominal | 202 | 0 | 0.0 | 0 |
| strict_LONG10_to_LONG9 | U0 | 202 | 1 | 16.0594 | 0 |
| strict_LONG10_to_LONG9 | U1 | 202 | 0.9752 | 8.0 | 0 |
| strict_LONG10_to_LONG9 | U2 | 202 | 0.604 | 3.8412 | 0 |
| strict_LONG9_to_LONG10 | nominal | 249 | 0 | 0.0 | 0 |
| strict_LONG9_to_LONG10 | U0 | 249 | 1 | 16.3775 | 0 |
| strict_LONG9_to_LONG10 | U1 | 249 | 1 | 8.0 | 0 |
| strict_LONG9_to_LONG10 | U2 | 249 | 0.8916 | 5.6267 | 0 |

## 末次 J1、保护余量与状态带

| fold | policy | n | before_guard_coverage | guarded_coverage | mean_width | upper_contains |
|---|---|---|---|---|---|---|
| conditional_LONG10_to_LONG9 | nominal | 110 | 0 | 0 | 0.0 | 0.9909 |
| conditional_LONG10_to_LONG9 | U0 | 110 | 1 | 1 | 29.3215 | 1 |
| conditional_LONG10_to_LONG9 | U1 | 110 | 0.8909 | 0.2 | 8.0 | 0.9909 |
| conditional_LONG10_to_LONG9 | U2 | 110 | 0.7909 | 0.0182 | 5.3547 | 0.9909 |
| conditional_LONG9_to_LONG10 | nominal | 80 | 0 | 0 | 0.0 | 0.975 |
| conditional_LONG9_to_LONG10 | U0 | 80 | 1 | 1 | 34.8329 | 1 |
| conditional_LONG9_to_LONG10 | U1 | 80 | 0.9625 | 0.3875 | 8.0 | 1 |
| conditional_LONG9_to_LONG10 | U2 | 80 | 0.975 | 0.3125 | 14.496 | 1 |
| replay | nominal | 190 | 0 | 0 | 0.0 | 0.9737 |
| replay | U0 | 190 | 0.9947 | 1 | 31.6083 | 1 |
| replay | U1 | 190 | 0.8947 | 0.4947 | 8.0 | 0.9947 |
| replay | U2 | 190 | 1 | 0.2684 | 14.3688 | 1 |
| strict_LONG10_to_LONG9 | nominal | 65 | 0 | 0 | 0.0 | 0.9846 |
| strict_LONG10_to_LONG9 | U0 | 65 | 1 | 1 | 30.296 | 1 |
| strict_LONG10_to_LONG9 | U1 | 65 | 0.9077 | 0.1846 | 8.0 | 0.9846 |
| strict_LONG10_to_LONG9 | U2 | 65 | 0.7846 | 0.0308 | 5.2299 | 0.9846 |
| strict_LONG9_to_LONG10 | nominal | 67 | 0 | 0 | 0.0 | 1 |
| strict_LONG9_to_LONG10 | U0 | 67 | 1 | 1 | 36.918 | 1 |
| strict_LONG9_to_LONG10 | U1 | 67 | 0.9851 | 0.3881 | 8.0 | 1 |
| strict_LONG9_to_LONG10 | U2 | 67 | 1 | 0.3731 | 14.5268 | 1 |

保护前后覆盖率均以历史状态带为参考。加保护余量会平移上下界。upper_contains 仅统计上界未早于状态带的比例。这些数不能替代实测最小 setup。

## 跨支路筛查

| fold | version | mode | basis | policy | correct_no_flag | correct_flag | failure_flag | failure_no_flag | unknown | read_flags |
|---|---|---|---|---|---|---|---|---|---|---|
| conditional_LONG10_to_LONG9 | V0 | A | local | nominal | 112 | 7 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V0 | A | local | U0 | 98 | 21 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V0 | A | local | U1 | 98 | 21 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V0 | A | local | U2 | 99 | 20 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V0 | A | sequence | nominal | 112 | 7 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V0 | A | sequence | U0 | 98 | 21 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V0 | A | sequence | U1 | 98 | 21 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V0 | A | sequence | U2 | 99 | 20 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V0 | B | local | nominal | 112 | 7 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V0 | B | local | U0 | 81 | 38 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V0 | B | local | U1 | 93 | 26 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V0 | B | local | U2 | 95 | 24 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V0 | B | sequence | nominal | 112 | 7 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V0 | B | sequence | U0 | 81 | 38 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V0 | B | sequence | U1 | 93 | 26 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V0 | B | sequence | U2 | 95 | 24 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V1 | A | local | nominal | 108 | 11 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V1 | A | local | U0 | 94 | 25 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V1 | A | local | U1 | 94 | 25 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V1 | A | local | U2 | 99 | 20 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V1 | A | sequence | nominal | 108 | 11 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V1 | A | sequence | U0 | 94 | 25 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V1 | A | sequence | U1 | 94 | 25 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V1 | A | sequence | U2 | 99 | 20 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V1 | B | local | nominal | 109 | 10 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V1 | B | local | U0 | 77 | 42 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V1 | B | local | U1 | 87 | 32 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V1 | B | local | U2 | 95 | 24 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V1 | B | sequence | nominal | 109 | 10 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V1 | B | sequence | U0 | 77 | 42 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V1 | B | sequence | U1 | 87 | 32 | 1 | 0 | 0 | 0 |
| conditional_LONG10_to_LONG9 | V1 | B | sequence | U2 | 95 | 24 | 1 | 0 | 0 | 0 |
| conditional_LONG9_to_LONG10 | V0 | A | local | nominal | 117 | 0 | 0 | 3 | 0 | 0 |
| conditional_LONG9_to_LONG10 | V0 | A | local | U0 | 92 | 25 | 3 | 0 | 0 | 10 |
| conditional_LONG9_to_LONG10 | V0 | A | local | U1 | 92 | 25 | 3 | 0 | 0 | 0 |
| conditional_LONG9_to_LONG10 | V0 | A | local | U2 | 89 | 28 | 3 | 0 | 0 | 0 |
| conditional_LONG9_to_LONG10 | V0 | A | sequence | nominal | 112 | 0 | 0 | 8 | 0 | 0 |
| conditional_LONG9_to_LONG10 | V0 | A | sequence | U0 | 91 | 21 | 7 | 1 | 0 | 10 |
| conditional_LONG9_to_LONG10 | V0 | A | sequence | U1 | 91 | 21 | 7 | 1 | 0 | 0 |
| conditional_LONG9_to_LONG10 | V0 | A | sequence | U2 | 88 | 24 | 7 | 1 | 0 | 0 |
| conditional_LONG9_to_LONG10 | V0 | B | local | nominal | 117 | 0 | 0 | 3 | 0 | 0 |
| conditional_LONG9_to_LONG10 | V0 | B | local | U0 | 62 | 55 | 3 | 0 | 0 | 11 |
| conditional_LONG9_to_LONG10 | V0 | B | local | U1 | 84 | 33 | 3 | 0 | 0 | 0 |
| conditional_LONG9_to_LONG10 | V0 | B | local | U2 | 90 | 27 | 3 | 0 | 0 | 0 |
| conditional_LONG9_to_LONG10 | V0 | B | sequence | nominal | 112 | 0 | 0 | 8 | 0 | 0 |
| conditional_LONG9_to_LONG10 | V0 | B | sequence | U0 | 61 | 51 | 7 | 1 | 0 | 11 |
| conditional_LONG9_to_LONG10 | V0 | B | sequence | U1 | 83 | 29 | 7 | 1 | 0 | 0 |
| conditional_LONG9_to_LONG10 | V0 | B | sequence | U2 | 89 | 23 | 7 | 1 | 0 | 0 |
| conditional_LONG9_to_LONG10 | V1 | A | local | nominal | 98 | 19 | 3 | 0 | 0 | 0 |
| conditional_LONG9_to_LONG10 | V1 | A | local | U0 | 84 | 33 | 3 | 0 | 0 | 9 |
| conditional_LONG9_to_LONG10 | V1 | A | local | U1 | 84 | 33 | 3 | 0 | 0 | 0 |
| conditional_LONG9_to_LONG10 | V1 | A | local | U2 | 88 | 29 | 3 | 0 | 0 | 0 |
| conditional_LONG9_to_LONG10 | V1 | A | sequence | nominal | 97 | 15 | 7 | 1 | 0 | 0 |
| conditional_LONG9_to_LONG10 | V1 | A | sequence | U0 | 83 | 29 | 7 | 1 | 0 | 9 |
| conditional_LONG9_to_LONG10 | V1 | A | sequence | U1 | 83 | 29 | 7 | 1 | 0 | 0 |
| conditional_LONG9_to_LONG10 | V1 | A | sequence | U2 | 87 | 25 | 7 | 1 | 0 | 0 |
| conditional_LONG9_to_LONG10 | V1 | B | local | nominal | 107 | 10 | 3 | 0 | 0 | 0 |
| conditional_LONG9_to_LONG10 | V1 | B | local | U0 | 57 | 60 | 3 | 0 | 0 | 9 |
| conditional_LONG9_to_LONG10 | V1 | B | local | U1 | 62 | 55 | 3 | 0 | 0 | 0 |
| conditional_LONG9_to_LONG10 | V1 | B | local | U2 | 90 | 27 | 3 | 0 | 0 | 0 |
| conditional_LONG9_to_LONG10 | V1 | B | sequence | nominal | 106 | 6 | 7 | 1 | 0 | 0 |
| conditional_LONG9_to_LONG10 | V1 | B | sequence | U0 | 56 | 56 | 7 | 1 | 0 | 9 |
| conditional_LONG9_to_LONG10 | V1 | B | sequence | U1 | 61 | 51 | 7 | 1 | 0 | 0 |
| conditional_LONG9_to_LONG10 | V1 | B | sequence | U2 | 89 | 23 | 7 | 1 | 0 | 0 |
| replay | V0 | A | local | nominal | 229 | 7 | 1 | 3 | 0 | 0 |
| replay | V0 | A | local | U0 | 190 | 46 | 4 | 0 | 0 | 10 |
| replay | V0 | A | local | U1 | 190 | 46 | 4 | 0 | 0 | 0 |
| replay | V0 | A | local | U2 | 183 | 53 | 4 | 0 | 0 | 0 |
| replay | V0 | A | sequence | nominal | 224 | 7 | 1 | 8 | 0 | 0 |
| replay | V0 | A | sequence | U0 | 189 | 42 | 8 | 1 | 0 | 10 |
| replay | V0 | A | sequence | U1 | 189 | 42 | 8 | 1 | 0 | 0 |
| replay | V0 | A | sequence | U2 | 182 | 49 | 8 | 1 | 0 | 0 |
| replay | V0 | B | local | nominal | 229 | 7 | 1 | 3 | 0 | 0 |
| replay | V0 | B | local | U0 | 143 | 93 | 4 | 0 | 0 | 11 |
| replay | V0 | B | local | U1 | 177 | 59 | 4 | 0 | 0 | 0 |
| replay | V0 | B | local | U2 | 180 | 56 | 4 | 0 | 0 | 0 |
| replay | V0 | B | sequence | nominal | 224 | 7 | 1 | 8 | 0 | 0 |
| replay | V0 | B | sequence | U0 | 142 | 89 | 8 | 1 | 0 | 11 |
| replay | V0 | B | sequence | U1 | 176 | 55 | 8 | 1 | 0 | 0 |
| replay | V0 | B | sequence | U2 | 179 | 52 | 8 | 1 | 0 | 0 |
| replay | V1 | A | local | nominal | 201 | 35 | 4 | 0 | 0 | 0 |
| replay | V1 | A | local | U0 | 177 | 59 | 4 | 0 | 0 | 9 |
| replay | V1 | A | local | U1 | 177 | 59 | 4 | 0 | 0 | 0 |
| replay | V1 | A | local | U2 | 182 | 54 | 4 | 0 | 0 | 0 |
| replay | V1 | A | sequence | nominal | 200 | 31 | 8 | 1 | 0 | 0 |
| replay | V1 | A | sequence | U0 | 176 | 55 | 8 | 1 | 0 | 9 |
| replay | V1 | A | sequence | U1 | 176 | 55 | 8 | 1 | 0 | 0 |
| replay | V1 | A | sequence | U2 | 181 | 50 | 8 | 1 | 0 | 0 |
| replay | V1 | B | local | nominal | 211 | 25 | 4 | 0 | 0 | 0 |
| replay | V1 | B | local | U0 | 129 | 107 | 4 | 0 | 0 | 10 |
| replay | V1 | B | local | U1 | 143 | 93 | 4 | 0 | 0 | 0 |
| replay | V1 | B | local | U2 | 180 | 56 | 4 | 0 | 0 | 0 |
| replay | V1 | B | sequence | nominal | 209 | 22 | 7 | 2 | 0 | 0 |
| replay | V1 | B | sequence | U0 | 128 | 103 | 8 | 1 | 0 | 10 |
| replay | V1 | B | sequence | U1 | 142 | 89 | 8 | 1 | 0 | 0 |
| replay | V1 | B | sequence | U2 | 179 | 52 | 8 | 1 | 0 | 0 |
| strict_LONG10_to_LONG9 | V0 | B | local | nominal | 66 | 8 | 1 | 0 | 45 | 0 |
| strict_LONG10_to_LONG9 | V0 | B | local | U0 | 49 | 25 | 1 | 0 | 45 | 0 |
| strict_LONG10_to_LONG9 | V0 | B | local | U1 | 57 | 17 | 1 | 0 | 45 | 0 |
| strict_LONG10_to_LONG9 | V0 | B | local | U2 | 58 | 16 | 1 | 0 | 45 | 0 |
| strict_LONG10_to_LONG9 | V0 | B | sequence | nominal | 66 | 8 | 1 | 0 | 45 | 0 |
| strict_LONG10_to_LONG9 | V0 | B | sequence | U0 | 49 | 25 | 1 | 0 | 45 | 0 |
| strict_LONG10_to_LONG9 | V0 | B | sequence | U1 | 57 | 17 | 1 | 0 | 45 | 0 |
| strict_LONG10_to_LONG9 | V0 | B | sequence | U2 | 58 | 16 | 1 | 0 | 45 | 0 |
| strict_LONG10_to_LONG9 | V1 | B | local | nominal | 64 | 10 | 1 | 0 | 45 | 0 |
| strict_LONG10_to_LONG9 | V1 | B | local | U0 | 47 | 27 | 1 | 0 | 45 | 0 |
| strict_LONG10_to_LONG9 | V1 | B | local | U1 | 53 | 21 | 1 | 0 | 45 | 0 |
| strict_LONG10_to_LONG9 | V1 | B | local | U2 | 58 | 16 | 1 | 0 | 45 | 0 |
| strict_LONG10_to_LONG9 | V1 | B | sequence | nominal | 64 | 10 | 1 | 0 | 45 | 0 |
| strict_LONG10_to_LONG9 | V1 | B | sequence | U0 | 47 | 27 | 1 | 0 | 45 | 0 |
| strict_LONG10_to_LONG9 | V1 | B | sequence | U1 | 53 | 21 | 1 | 0 | 45 | 0 |
| strict_LONG10_to_LONG9 | V1 | B | sequence | U2 | 58 | 16 | 1 | 0 | 45 | 0 |
| strict_LONG9_to_LONG10 | V0 | B | local | nominal | 105 | 0 | 0 | 2 | 13 | 0 |
| strict_LONG9_to_LONG10 | V0 | B | local | U0 | 55 | 50 | 2 | 0 | 13 | 11 |
| strict_LONG9_to_LONG10 | V0 | B | local | U1 | 74 | 31 | 2 | 0 | 13 | 0 |
| strict_LONG9_to_LONG10 | V0 | B | local | U2 | 80 | 25 | 2 | 0 | 13 | 0 |
| strict_LONG9_to_LONG10 | V0 | B | sequence | nominal | 100 | 0 | 0 | 7 | 13 | 0 |
| strict_LONG9_to_LONG10 | V0 | B | sequence | U0 | 54 | 46 | 6 | 1 | 13 | 11 |
| strict_LONG9_to_LONG10 | V0 | B | sequence | U1 | 73 | 27 | 6 | 1 | 13 | 0 |
| strict_LONG9_to_LONG10 | V0 | B | sequence | U2 | 79 | 21 | 6 | 1 | 13 | 0 |
| strict_LONG9_to_LONG10 | V1 | B | local | nominal | 91 | 14 | 2 | 0 | 13 | 0 |
| strict_LONG9_to_LONG10 | V1 | B | local | U0 | 53 | 52 | 2 | 0 | 13 | 9 |
| strict_LONG9_to_LONG10 | V1 | B | local | U1 | 55 | 50 | 2 | 0 | 13 | 0 |
| strict_LONG9_to_LONG10 | V1 | B | local | U2 | 80 | 25 | 2 | 0 | 13 | 0 |
| strict_LONG9_to_LONG10 | V1 | B | sequence | nominal | 90 | 10 | 6 | 1 | 13 | 0 |
| strict_LONG9_to_LONG10 | V1 | B | sequence | U0 | 52 | 48 | 6 | 1 | 13 | 9 |
| strict_LONG9_to_LONG10 | V1 | B | sequence | U1 | 54 | 46 | 6 | 1 | 13 | 0 |
| strict_LONG9_to_LONG10 | V1 | B | sequence | U2 | 79 | 21 | 6 | 1 | 13 | 0 |

## 本窗偏差与关键窗口

| case | module | start | mode | initial | local_target | observed | hops | last_J1 | ready | U2_hi | U2_read_margin | U2_pairs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A5_LONG10_COLLISION_PROBE | B | 800.0 | A | 0 | 37 | 35 | 4 | 906.37 | 911.37 | 930.59 | 69.76 | ['B1:D2/C0'] |
| A5_LONG10_COLLISION_PROBE | B | 800.0 | B | 0 | 37 | 35 | 4 | 905.84 | 910.84 | 930.07 | 70.28 | ['B1:D2/C0'] |
| A5_LONG10_COLLISION_PROBE | B | 1520.0 | A | 208 | 239 | 237 | 1 | 1576.48 | 1581.48 | 1586.22 | 134.13 | ['B1:D1/C0'] |
| A5_LONG10_COLLISION_PROBE | B | 1520.0 | B | 208 | 239 | 237 | 1 | 1575.225 | 1580.225 | 1585.65 | 134.7 | ['B1:D1/C0'] |
| A5_LONG10_COLLISION_PROBE | B | 1880.0 | A | 474 | 493 | 493 | 1 | 1932.76 | 1937.76 | 1942.5 | 137.85 | [] |
| A5_LONG10_COLLISION_PROBE | B | 1880.0 | B | 474 | 493 | 493 | 1 | 1932.62 | 1937.62 | 1943.045 | 137.305 | [] |
| A5_LONG10_COLLISION_PROBE | B | 2330.0 | A | 0 | 37 | 35 | 4 | 2436.37 | 2441.37 | 2460.59 | 69.76 | ['B1:D2/C0'] |
| A5_LONG10_COLLISION_PROBE | B | 2330.0 | B | 0 | 37 | 35 | 4 | 2435.84 | 2440.84 | 2460.07 | 70.28 | ['B1:D2/C0'] |
| A5_LONG9_COLLISION_PROBE | A | 1480.0 | A | 570 | 615 | 611 | 4 | 1573.67 | 1578.67 | 1597.89 | 82.46 | ['B2:D1/C0', 'B2:D2/C0'] |
| A5_LONG9_COLLISION_PROBE | A | 1480.0 | B | 570 | 615 | 611 | 4 | 1573.66 | 1578.66 | 1597.89 | 82.46 | ['B2:D1/C0', 'B2:D2/C0'] |
| TS07_LONG10_CARRY_DELAY1 | B | 800.0 | A | 0 | 37 | 37 | 4 | 909.97 | 914.97 | 934.19 | 66.16 | ['B1:D2/C0'] |
| TS07_LONG10_CARRY_DELAY1 | B | 800.0 | B | 0 | 37 | 37 | 4 | 909.44 | 914.44 | 933.67 | 66.68 | ['B1:D2/C0'] |
| TS07_LONG10_CARRY_DELAY1 | B | 1880.0 | A | 494 | 513 | 513 | 8 | 2052.52 | 2057.52 | 2063.72 | 16.63 | [] |
| TS07_LONG10_CARRY_DELAY1 | B | 1880.0 | B | 494 | 513 | 513 | 8 | 2052.5 | 2057.5 | 2063.71 | 16.64 | [] |

## 最长 COUNT 相对源时刻

| case | version | mode | observed | predicted | last_J1 | error | actual_slowest | predicted_slowest | same_slowest |
|---|---|---|---|---|---|---|---|---|---|
| TS01_LONG10_CARRY_DELAY4 | V0 | A | 182.32 | 191.51 | 186.51 | 9.19 | ['B1880.0'] | ['B1880.0'] | True |
| TS02_LONG10_LOCAL_HIGH_FIRST | V0 | A | 182.36 | 190.79 | 185.79 | 8.43 | ['B1880.0'] | ['B1880.0'] | True |
| TS05_LONG10_CARRY_DELAY2 | V0 | A | 175.46 | 184.31 | 179.31 | 8.85 | ['B1880.0'] | ['B1880.0'] | True |
| TS07_LONG10_CARRY_DELAY1 | V0 | A | 172.03 | 180.71 | 175.71 | 8.68 | ['B1880.0'] | ['B1880.0'] | True |
| TS01_LONG10_CARRY_DELAY4 | V0 | B | 182.32 | 191.49 | 186.49 | 9.17 | ['B1880.0'] | ['B1880.0'] | True |
| TS02_LONG10_LOCAL_HIGH_FIRST | V0 | B | 182.36 | 191.49 | 186.49 | 9.13 | ['B1880.0'] | ['B1880.0'] | True |
| TS05_LONG10_CARRY_DELAY2 | V0 | B | 175.46 | 184.29 | 179.29 | 8.83 | ['B1880.0'] | ['B1880.0'] | True |
| TS07_LONG10_CARRY_DELAY1 | V0 | B | 172.03 | 180.69 | 175.69 | 8.66 | ['B1880.0'] | ['B1880.0'] | True |
| TS01_LONG10_CARRY_DELAY4 | V1 | A | 182.32 | 188.32 | 183.32 | 6.0 | ['B1880.0'] | ['B1880.0'] | True |
| TS02_LONG10_LOCAL_HIGH_FIRST | V1 | A | 182.36 | 187.6 | 182.6 | 5.24 | ['B1880.0'] | ['B1880.0'] | True |
| TS05_LONG10_CARRY_DELAY2 | V1 | A | 175.46 | 181.12 | 176.12 | 5.66 | ['B1880.0'] | ['B1880.0'] | True |
| TS07_LONG10_CARRY_DELAY1 | V1 | A | 172.03 | 177.52 | 172.52 | 5.49 | ['B1880.0'] | ['B1880.0'] | True |
| TS01_LONG10_CARRY_DELAY4 | V1 | B | 182.32 | 188.3 | 183.3 | 5.98 | ['B1880.0'] | ['B1880.0'] | True |
| TS02_LONG10_LOCAL_HIGH_FIRST | V1 | B | 182.36 | 188.3 | 183.3 | 5.94 | ['B1880.0'] | ['B1880.0'] | True |
| TS05_LONG10_CARRY_DELAY2 | V1 | B | 175.46 | 181.1 | 176.1 | 5.64 | ['B1880.0'] | ['B1880.0'] | True |
| TS07_LONG10_CARRY_DELAY1 | V1 | B | 172.03 | 177.5 | 172.5 | 5.47 | ['B1880.0'] | ['B1880.0'] | True |
| TS03_LONG9_CARRY_DELAY4 | V0 | A | 142.01 | 152.05 | 147.05 | 10.04 | ['B3410.0'] | ['B3410.0'] | True |
| TS04_LONG9_LOCAL_HIGH_FIRST | V0 | A | 141.89 | 151.16 | 146.16 | 9.27 | ['B3410.0'] | ['B3410.0'] | True |
| TS06_LONG9_CARRY_DELAY2 | V0 | A | 135.14 | 144.85 | 139.85 | 9.71 | ['B3410.0'] | ['B3410.0'] | True |
| TS08_LONG9_CARRY_DELAY1 | V0 | A | 134.65 | 141.25 | 136.25 | 6.6 | ['A3820.0'] | ['B3410.0'] | False |
| TS03_LONG9_CARRY_DELAY4 | V0 | B | 142.01 | 151.16 | 146.16 | 9.15 | ['B3410.0'] | ['B3410.0'] | True |
| TS04_LONG9_LOCAL_HIGH_FIRST | V0 | B | 141.89 | 151.16 | 146.16 | 9.27 | ['B3410.0'] | ['B3410.0'] | True |
| TS06_LONG9_CARRY_DELAY2 | V0 | B | 135.14 | 143.96 | 138.96 | 8.82 | ['B3410.0'] | ['B3410.0'] | True |
| TS08_LONG9_CARRY_DELAY1 | V0 | B | 134.65 | 140.36 | 135.36 | 5.71 | ['A3820.0'] | ['B3410.0'] | False |
| TS03_LONG9_CARRY_DELAY4 | V1 | A | 142.01 | 148.86 | 143.86 | 6.85 | ['B3410.0'] | ['B3410.0'] | True |
| TS04_LONG9_LOCAL_HIGH_FIRST | V1 | A | 141.89 | 147.97 | 142.97 | 6.08 | ['B3410.0'] | ['B3410.0'] | True |
| TS06_LONG9_CARRY_DELAY2 | V1 | A | 135.14 | 141.66 | 136.66 | 6.52 | ['B3410.0'] | ['B3410.0'] | True |
| TS08_LONG9_CARRY_DELAY1 | V1 | A | 134.65 | 138.06 | 133.06 | 3.41 | ['A3820.0'] | ['B3410.0'] | False |
| TS03_LONG9_CARRY_DELAY4 | V1 | B | 142.01 | 147.97 | 142.97 | 5.96 | ['B3410.0'] | ['B3410.0'] | True |
| TS04_LONG9_LOCAL_HIGH_FIRST | V1 | B | 141.89 | 147.97 | 142.97 | 6.08 | ['B3410.0'] | ['B3410.0'] | True |
| TS06_LONG9_CARRY_DELAY2 | V1 | B | 135.14 | 140.77 | 135.77 | 5.63 | ['B3410.0'] | ['B3410.0'] | True |
| TS08_LONG9_CARRY_DELAY1 | V1 | B | 134.65 | 137.17 | 132.17 | 2.52 | ['A3820.0'] | ['B3410.0'] | False |

## 边界与解释

B0 使用完整组合。低位接收与 J1 到 CB 分开。B0 内部和高位的未测结保留代理。CT 六级对照不支持任意深度的 J11 路由拟合。SHIFT 诊断不参与 COUNT 标定。

同集误差下降不保证尾部改善。重点复核 WORST.csv 的 TS08 窗口、严格留出未覆盖掩码以及跨族区间覆盖率。TS08 的最慢窗口定位与历史不一致。严格留出中缺失的窗口不进入可配对事件统计。MISSES.csv 只列能判断且未标记的偏差，UNKNOWN 见 UNSUPPORTED_CASES.csv。

大表与本报告在服务器同一目录。参数候选不替代 V0。physical_review=PENDING。
