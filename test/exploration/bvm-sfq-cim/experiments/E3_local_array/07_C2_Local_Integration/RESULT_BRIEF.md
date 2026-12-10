# 四组运行与待审阅窗口

|运行|读窗|raw 字节|样本数|HTML 字节（总览 / C0 / 存储）|逐窗数值|
|---|---:|---:|---:|---|---|
|U0|3|54,833,053|41,499|7,347,094|[各列](../../../runs/C2_LOCAL4X4_U0_A01/columns.csv) · [各格](../../../runs/C2_LOCAL4X4_U0_A01/cells.csv) · [写入](../../../runs/C2_LOCAL4X4_U0_A01/programming.csv)|
|DIAG|8|172,516,555|131,499|12,790,836|[各列](../../../runs/C2_LOCAL4X4_DIAG_A01/columns.csv) · [各格](../../../runs/C2_LOCAL4X4_DIAG_A01/cells.csv) · [写入](../../../runs/C2_LOCAL4X4_DIAG_A01/programming.csv)|
|U1|18|243,621,424|191,499|19,913,500 / 7,079,001|[各列](../../../runs/C2_LOCAL4X4_U1_A01/columns.csv) · [各格](../../../runs/C2_LOCAL4X4_U1_A01/cells.csv) · [写入](../../../runs/C2_LOCAL4X4_U1_A01/programming.csv)|
|MIX|10|262,149,009|201,498|17,964,553 / 7,585,037 / 8,532,872|[各列](../../../runs/C2_LOCAL4X4_MIX_A01/columns.csv) · [各格](../../../runs/C2_LOCAL4X4_MIX_A01/cells.csv) · [写入](../../../runs/C2_LOCAL4X4_MIX_A01/programming.csv)|

## 波形定位

DIAG 的 C0 在 [515,615)、[915,1015)、[1015,1115) ps 的登记预期各为 1，实测净面积各接近 0 Φ₀。U1 的 [1515,1615) ps 输入 0111，四列面积各约 2 Φ₀，预期各为 3。[1615,1715)、[1815,1915) ps 为全选，四列面积各约 3 Φ₀，预期各为 4。以上对应量仅用于定位。MIX 可对照 [1515,1615) ps 的 1011 和随后两个连续全选窗。

[全体数值与 QA](analysis/output_qa.json) · [浏览器实开记录](analysis/browser_qa.json)

7 个波形页合计 81,212,893 字节。离线包内 index.html 为 1,128 字节，本地导航为 1,226 字节。三页 Chrome 离线实开通过；7 页的全部实存数据数组均完成逐点核验。MIX 存储页的交互实开采用 [915,1215) ps 的 30,000 个样点，覆盖最后一次定点写、零输入和首次选行读。

四组文件共标记 98 个含多峰活动段的列—读窗。156 个列—读窗在 ±10 µV 门限下均无活动段触及窗口边缘。MIX 的最后 5 ps 描述量在各读窗间的最大值为 2.006 nV；稳定性与有效 SFQ 数留待人工判读。

[五个 ZIP 的大小及 SHA-256](PACKAGE_INDEX.csv) · [逐成员文件大小及 SHA-256](FILE_INDEX.csv)
