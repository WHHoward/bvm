# T1_C1_N2_X0011

W=1111/1111/1111/1111，X=0011（R0→R3），265 ps 读槽内各选中行 SE 总源为 480 µA。登记 (N, Carry, Sum)=(2,1,0)，前提为读前 T1 为空态。15 ps 全局清零，65、115、165、215 ps 逐行写 1，226 ps 写入结束。315 ps 为单次时钟触发源起点；实际 CLK 在 t1_c1.html 中查看。365 ps 为观察终点。

从仓库根目录运行：
```bash
cd test/exploration/bvm-sfq-cim/manual/local_c2_t1_c1/T1_C1_N2_X0011
bash run.sh --html
```
修改 stimulus.inc 中的源、deck.cir 中的接线或探针、sources_work/ 中的器件后再次执行，即生成独立 results/ 目录。仅仿真用 `bash run.sh`；只重画用 `bash run.sh --html-only results/RUN`。

OUT_C1 同时为 T1 的 I 端。S_C1、C_C1 为原始引脚，SUM_OUT_C1、CARRY_OUT_C1 为各自两级 jtl2 后的 12 Ω 端。CARRY 的这条观察链是本轮新连接。[完整接口与探针](../README.md)

本次 [raw 与八份 HTML](results/20261211_152607_djiKMf/) · [实际输入及机械 QA](evidence/20261211_152607_djiKMf/run_qa.json)。
