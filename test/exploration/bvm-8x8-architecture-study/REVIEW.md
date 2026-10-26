# 有界自审与证据边界

【设计假设】这是实现者执行的数值/对抗自检，不是独立物理审计。使用仓库 `josim-experiment`、`reviewer-numerical`、`reviewer-adversarial` 技能，把架构假设、整数证明和实际网表盘点分开。未对历史raw作科学审阅。

| 隐蔽错误假设 | 实际检查 | 结果/证据类别 |
|---|---|---|
| 4×4 stub与乘法oracle共享同一乘法错误 | stub由V9位权16项求和；oracle独立Python A*B，并另用8行bitwise ripple-add；三架构分别穷举65536对 | 已由数学模型验证；model_results.json |
| 8位交叉项截断，或高项移位错一位 | 225+225需9位；对255×255注入8位截断/高项左移7的错误，要求与oracle不符；独立宽度guard拒绝450装8位及65025装15位 | 已由数学模型验证；mutation_checks / unit tests |
| A/B nibble或B列位序颠倒 | 16个one-hot row/column映射、所有256个理想4×4输入、0x12×0x34与0xAB×0xCD逐槽轨迹；注入列指数反向错误 | 已由数学模型验证；test_models / example_traces.json |
| 复用后0结果残留上轮1，或跨槽污染 | 全穷举使用同一组状态对象；另测最大值→0→非对称→0序列；每槽clear，tx/slot关闭匹配，拒绝未打开/已关闭/重叠捕获窗；单核每事务ACC重置 | 已由数学模型验证（仅理想数字状态） |
| include的MERGE、注释器件或JTL命名混淆导致资源虚高 | 只解析激活X与B行、验证端口数并展开；MERGE活跃0、array/carry sJTL分别20/11；每实例提供原路径及行号 | 已由网表证实；netlist_audit / instance_inventory |
| 把模板历史注释或旧记忆当作当前拓扑 | 检查实际BVM引脚SE_Rr、激活D6双CB；电气主体与注册V9参考忽略print/tran/comments后逐行相同 | 已由网表证实 |
| 复制核心数被当作完整新系统器件数 | 资源表明确只统计核心复制部分；新增捕获、加法、时钟/输入分配、reset控制器件均UNKNOWN；逻辑数据位不换算DFF/JJ | 设计假设，待物理验证 |
| 逻辑穷举被当成SFQ/吞吐验证 | 模型核心合同显式理想化，无JJ/波形/物理时间；延迟/II使用符号条件；现有264行索引科学状态仍NOT_ANALYZED | 待物理验证；数学正确性不升级物理状态 |

【已由数学模型验证】穷举精确整数使用无溢出Python整数，在每节点先检查范围、再保存；未通过低位mask修补计算结果。nibble提取的mask是输入分解，错误注入中的mask是故意的失败样例。非均匀raw采样、相位单位、同JJ面积积分、数值收敛均NOT_APPLICABLE：本研究不读取raw值、不执行物理仿真。

【已由网表证实】`verification.json`记录源commit、Python版本、输入哈希前后核对、脚本/文档/模型结果哈希、单元测试数及JoSIM调用0。源码输入还与固定commit中的文件逐字节核对，防止只信旧manifest或拿修改过的live源来统计。该检查不宣称逐个重算全部历史raw；历史raw没有被研究脚本打开。

【待物理验证】最强剩余前提是“V9每个调用都会产生可被新接口正确捕获的4×4乘积”。若该前提不成立，8×8数学分解仍成立，但该物理系统不能据此判为功能正确。核心恢复、BVM保持、不同输入连续切换、位间偏斜、SFQ加法truth table和外围负载均留待用户批准后新实验。
