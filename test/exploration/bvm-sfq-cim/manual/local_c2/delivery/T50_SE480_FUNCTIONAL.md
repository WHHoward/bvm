# 480 µA Local 小批次补测

[四组原始 CSV、ZIP 字节数及 SHA-256](T50_SE480_FUNCTIONAL_RUNS.csv)。输入位序为 R0→R3，列位序为 C0→C3。每组一次求解；实际网表、激励、器件源及脚本对应提交 62a9062e4b6b820dacd30a7636504606511695c1，逐文件哈希来自运行副本。

| case | 登记输入 | 登记预期列输出 | 本地 HTML | 实际运行记录 |
|---|---|---|---|---|
| [DIAG_R1_T50_SE480_LOCAL](../DIAG_R1_T50_SE480_LOCAL/README.md) | 0100 | (0,1,0,0) | [R1 读出](../DIAG_R1_T50_SE480_LOCAL/results/20261210_213701_qkjwhc/bvm_R1_read.html) · [C1 传播](../DIAG_R1_T50_SE480_LOCAL/results/20261210_213701_qkjwhc/local_path_C1.html) · [四列 OUT](../DIAG_R1_T50_SE480_LOCAL/results/20261210_213701_qkjwhc/res.html) | [20261210_213701_qkjwhc](../DIAG_R1_T50_SE480_LOCAL/evidence/20261210_213701_qkjwhc/run_qa.json) |
| [DIAG_R2_T50_SE480_LOCAL](../DIAG_R2_T50_SE480_LOCAL/README.md) | 0010 | (0,0,1,0) | [R2 读出](../DIAG_R2_T50_SE480_LOCAL/results/20261210_213708_OXrmBM/bvm_R2_read.html) · [C2 传播](../DIAG_R2_T50_SE480_LOCAL/results/20261210_213708_OXrmBM/local_path_C2.html) · [四列 OUT](../DIAG_R2_T50_SE480_LOCAL/results/20261210_213708_OXrmBM/res.html) | [20261210_213708_OXrmBM](../DIAG_R2_T50_SE480_LOCAL/evidence/20261210_213708_OXrmBM/run_qa.json) |
| [DIAG_R3_T50_SE480_LOCAL](../DIAG_R3_T50_SE480_LOCAL/README.md) | 0001 | (0,0,0,1) | [R3 读出](../DIAG_R3_T50_SE480_LOCAL/results/20261210_213717_TGAeMF/bvm_R3_read.html) · [C3 传播](../DIAG_R3_T50_SE480_LOCAL/results/20261210_213717_TGAeMF/local_path_C3.html) · [四列 OUT](../DIAG_R3_T50_SE480_LOCAL/results/20261210_213717_TGAeMF/res.html) | [20261210_213717_TGAeMF](../DIAG_R3_T50_SE480_LOCAL/evidence/20261210_213717_TGAeMF/run_qa.json) |
| [U0_ALL_T50_SE480_LOCAL](../U0_ALL_T50_SE480_LOCAL/README.md) | 1111 | (0,0,0,0) | [R0 读出](../U0_ALL_T50_SE480_LOCAL/results/20261210_213723_zafcgc/bvm_R0_read.html) · [C0 传播](../U0_ALL_T50_SE480_LOCAL/results/20261210_213723_zafcgc/local_path_C0.html) · [四列 OUT](../U0_ALL_T50_SE480_LOCAL/results/20261210_213723_zafcgc/res.html) | [20261210_213723_zafcgc](../U0_ALL_T50_SE480_LOCAL/evidence/20261210_213723_zafcgc/run_qa.json) |

R0 已有运行直接引用 [20261210_210732_IGLOgP](../DIAG_R0_T50_SE480_LOCAL/README.md)。以上预期为输入登记，功能判读由用户与阿序完成。每个 ZIP 仅含 raw.csv。
