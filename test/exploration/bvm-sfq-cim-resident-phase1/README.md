# BVM-SFQ CIM 权重驻留第一阶段

[预注册](PREFLIGHT.md) · [实验矩阵](experiment.yaml) · [源文件清单](SOURCE_MANIFEST.json)

E1 为单 BVM 与独立 QB 的八槽读出。E2 为 C0→C1→C2→C3 的同列四级读出，字符串从左到右也按该顺序排列。E2-01 和 E2-02 的每一行各使用一个独立 attempt，E2-03 八个输入槽共用一次写入。

| 实验 | 运行目录 |
| --- | --- |
| E1-01 | [E1-01_A01](runs/E1-01_A01/) |
| E1-02 | [E1-02_A01](runs/E1-02_A01/) |
| E1-03 | [E1-03_A01](runs/E1-03_A01/) |
| E2-01_W1111_X0000 | [E2-01_W1111_X0000_A01](runs/E2-01_W1111_X0000_A01/) |
| E2-01_W1111_X1000 | [E2-01_W1111_X1000_A01](runs/E2-01_W1111_X1000_A01/) |
| E2-01_W1111_X1100 | [E2-01_W1111_X1100_A01](runs/E2-01_W1111_X1100_A01/) |
| E2-01_W1111_X1110 | [E2-01_W1111_X1110_A01](runs/E2-01_W1111_X1110_A01/) |
| E2-01_W1111_X1111 | [E2-01_W1111_X1111_A01](runs/E2-01_W1111_X1111_A01/) |
| E2-02_W0000_X1111 | [E2-02_W0000_X1111_A01](runs/E2-02_W0000_X1111_A01/) |
| E2-02_W1010_X0101 | [E2-02_W1010_X0101_A01](runs/E2-02_W1010_X0101_A01/) |
| E2-02_W1010_X1010 | [E2-02_W1010_X1010_A01](runs/E2-02_W1010_X1010_A01/) |
| E2-02_W1010_X1111 | [E2-02_W1010_X1111_A01](runs/E2-02_W1010_X1111_A01/) |
| E2-02_W1111_X0001 | [E2-02_W1111_X0001_A01](runs/E2-02_W1111_X0001_A01/) |
| E2-02_W1111_X0101 | [E2-02_W1111_X0101_A01](runs/E2-02_W1111_X0101_A01/) |
| E2-03 | [E2-03_A01](runs/E2-03_A01/) |

每个运行目录的 `probe_manifest.csv` 指定支路的正方向或电压参考节点。存储环路记录 L_M1、L_M2、L_M3、L_PM 四支路。QB 输出电流取 L3。E2 的 sJTL 入口/出口电流取 L1/L2，CB 取 L1/L4。级间节点电压记录在 MERGE 和 LINK，最终记录 V(OUT) 与 I(R_TERM)。

归档中每个 attempt 包含 `raw.csv`、`res.html`、`run.log` 与记录网表、配置、通道、采样范围和哈希的 manifest。依赖和重放方式见下方。科研审阅状态为 AWAITING_SCIENTIFIC_REVIEW。

## 手动操作

需要 Python 3.11 或更新版。绘图使用 Plotly、pandas 和 NumPy。ZIP 内有已固定哈希的 Linux x86-64 JoSIM 与绘图脚本。在 checkout 内优先使用校验通过的 `build/josim-cli`。解包后若需重放，先对相应目录执行 `chmod +x fixture/josim-cli runs/*/run.sh`。

```bash
bash runs/E1-01_A01/run.sh --check
bash runs/E1-01_A01/run.sh --new-attempt A02
```

第二条命令独立创建 A02，一次只解一个已登记网表。参数映射沿用 A01 的冻结快照，实际 attempt ID 在 A02 的 metadata。按需绘图可对既有 raw 手动调用 `fixture/josim-plot2.py`，探针从相应 manifest 选取。
