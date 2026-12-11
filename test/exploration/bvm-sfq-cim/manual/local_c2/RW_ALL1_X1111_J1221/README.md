# RW_ALL1_X1111_J1221

协议为**全局清零后的逐行选择性写 1**。W=1111 / 1111 / 1111 / 1111（R0→R3，行内 C0→C3），X=1111（R0→R3）。理论预期 C0→C3 为 (4, 4, 4, 4)。目标 0 位由全局清零建立。每条选中的 WL/BL 各为 ±400 µA，写脉冲 1/9/1 ps。每条选中的行 SE 各为 480 µA，读脉冲 1/5/1 ps；读取期间 WL/BL 源为 0。四列均为 J1221，每列末端 2 Ω。

| 操作 | 脉冲起止 ps | 激活线 | 拍结束后的目标矩阵（R0/R1/R2/R3） | 随后源静默区间 ps |
|---|---|---|---|---|
| 清零 | 15–26 | 全部 WL 与 BL（−400 µA） | 0000/0000/0000/0000 | [26,65) |
| 写 R0 | 65–76 | WL_R0, BL_C0, BL_C1, BL_C2, BL_C3 | 1111 / 0000 / 0000 / 0000 | [76,115) |
| 写 R1 | 115–126 | WL_R1, BL_C0, BL_C1, BL_C2, BL_C3 | 1111 / 1111 / 0000 / 0000 | [126,165) |
| 写 R2 | 165–176 | WL_R2, BL_C0, BL_C1, BL_C2, BL_C3 | 1111 / 1111 / 1111 / 0000 | [176,215) |
| 写 R3 | 215–226 | WL_R3, BL_C0, BL_C1, BL_C2, BL_C3 | 1111 / 1111 / 1111 / 1111 | [226,265) |
| 读 | 265–272 | SE_R0, SE_R1, SE_R2, SE_R3 | 1111 / 1111 / 1111 / 1111 | [272,350) |

表中时刻为源激励起止；静默区间可对照 weights.html 中 16 格实际 L_M2 波形。采样从启动开始，.tran 0.01p 350p。

从仓库根目录执行下列命令。修改 stimulus.inc 可改变下一次运行的 PWL，deck.cir 保存连接、探针和瞬态设置，sources_work/ 保存器件参数。每次运行都在 results/ 下另建目录并保存输入副本。

```bash
cd test/exploration/bvm-sfq-cim/manual/local_c2/RW_ALL1_X1111_J1221
bash run.sh --html
```

仅仿真用 `bash run.sh`；已有结果只重画用 `bash run.sh --html-only results/RUN`，将 RUN 换为实际目录名。

本次 [运行目录](results/20261211_140417_rav8R2/) · [QB 输入与输出](results/20261211_140417_rav8R2/qb_input_output.html) · [C1 来源](results/20261211_140417_rav8R2/bvm_sources_C1.html) · [C1 路径](results/20261211_140417_rav8R2/local_path_C1.html) · [列输出](results/20261211_140417_rav8R2/res.html) · [输入及校验](evidence/20261211_140417_rav8R2/run_qa.json)。
