# BVM-CIM 时序提取 V0

只读整理 [3767f2c4](https://github.com/WHHoward/bvm/commit/3767f2c412a90f3c5617a1392735c20251ec0ee7) 时已有登记。输入清单 [RUNS.txt](RUNS.txt) 逐行给出用例、运行 ID、登记文件摘要。保留异常和静默窗，所有记录均为 JoSIM 仿真观测，物理审查 PENDING。未求解、拟合、扫描或定义安全间隔。

## 入口

- [数据清单](DATASET_MANIFEST.csv) 按整次运行列出来源、原始文件摘要、输入与拓扑。相同 input_group 表示可比较的载荷序列。独立重复、参数对照和相同用例内的多个脉冲存在相关性。分组时同时检查 input_family、拓扑和控制时序。既往已用窗口所在的运行保守标记为 YES_OR_RELATED。UNKNOWN 不能视为新的盲测。本版不分配训练或验证集。
- [覆盖统计](COVERAGE.csv) 与 [按标记细分](BY_PARAMETER.csv) 区分有观测值的记录、能计算的时差、证据支持的匹配、歧义及未探测。usable 可包含静默积分和状态观察。measured_delays 为数值时差，confirmed_delays 为其中有交叉证据支持的匹配。每行是一个测量或比较关系，不能相加求 SFQ 数量。
- [长进位与对照](LONG_WINDOWS.csv) 保留 A5 和 TS 的全部 COUNT。详见 [缺失与限制](MISSING_DATA.md) 和 [机械检查](EXTRACTION_QA.json)。
- 完整表与脚本同在服务器 active 的 `research/timing-model/extraction_v0/`。Research Bridge 使用 `lab.bvm.runs`，数据集标识 `TIMING_MODEL/extraction_v0`。用 get_experiment_files 查看摘要，用 get_experiment_result 的 file、start_line、lines 按页读取，按 next_start_line 继续。CASE_RANGES.csv 列出每次运行在每张表中的起止行号，1 为表头。数据集标识仅用于读表，不是新的电路运行。
- TIMING_EVENTS.csv 的 event_id 连接分类表。source_event_id 为时间标记键或父记录标识。source_signal、target_signal 在 JJ 记录中采用探针括号内的结名，在电压记录中采用节点名。trigger_ps 为调度来源，source_time_ps 由具体标记类型确定。物理方向、版本、受端和器件映射见 TOPOLOGY_MAP.json，按 topology_id 和 probe_set 查询。原始文件的 Bridge 逻辑位置由 bridge_path 标出，原有权限独立生效。

## 标记与窗口

1. ps、mV、µA、rad、Φ₀。只对时间索引作 10⁻⁶ ps 舍入以确定半开窗，积分按原始秒列与伏特值做梯形积分，Φ₀ = 2.067833848 × 10⁻¹⁵ Wb。唯一允许的 0.17→0.19 ps 间隔保留，不插值。电流极值按网表探针正方向，绝对时间与时差分列。
2. VOLTAGE_ACTIVITY 保留完整窗口、正负及净积分、全部达到绝对门限的局部极值。VOLTAGE_SEGMENTS 每行是连续 ≥0.30 mV 的活动区段，起止为首末达阈样点，积分仅覆盖这两点之间。等高平台取首点。电压峰不等于 SFQ 事件。
3. JUNCTION_ACTIVITY 沿用 CT 的展开相位，以前置窗中位相位为基线，记录 floor((φ−φ基线)/(2π)+0.5) 改变的首个样点。净圈数按正式窗首末相位差求取。残差为净圈数减同结同方向电压面积。保留反向、重复和不完整跨带。CT09–17 直接复用同窗冻结诊断中的逐结记录和已有积分。CT 的长窗为预置 [180,400)、初态 [400,460)、正式 [460,650)、末态 [720,780) ps。短窗分别为 [75,150)、[150,165)、[165,330)、[300,340) ps。阵列默认以前 5 ps 作参考。
4. CONFIRMED 只表示指定端点匹配。沿用 CT 的局部相位与同结积分筛查，正向序列无反跨、净圈与积分各距正向次数不超过 0.20、残差不超过 0.03，逐序配对还要求等长和正时序。DC/SFQ 的输出支持检查按 B02 正向、B01 负向、B03 正向、输出面积和后续 jtl2 的输入结证据联合登记。触发 Carry 的输入按实测初态与输入跨带奇偶顺序取，要求末态、J11 与 Carry 面积相容。歧义用 AMBIGUOUS 并保留候选。VOLTAGE_ONLY 只支持节点活动。STATE_BAND 只描述状态。STRUCTURAL 只描述连接。N/A 不适用，NOT_PROBED 缺探针，UNKNOWN 不可唯一确定。空列表表示该窗口内无对应标记。
5. BVM L_M2 采用 A4 的 −43.6297/+43.6297 µA 参考中心。T1.L9、D²FF.L7、Result.L3 依次沿用 CT 的 20.274/191.4931、119.7835/423.5666、25.5903/201.6009 µA 参考，半宽为中心距三分之一。整窗判带，逐样点进出记录于 band_trace。末态建立指最后一次进入并保持到该窗口结束。全程未离带以窗首为左删失界，already_in_band 标出。跨版本的非 T1 参考只能作为工程对照。
6. 对每位 COUNT 从源触发到本位 READ pin 0.30 mV 首达之前，未观察到引脚活动时退至 READ 源边界。另列源边界前一采样点。末态取最后 1 ps 整窗，各位值和最晚进入时刻联合登记。只有全部达到理论目标才填目标建立值。首个实际引脚起点减该值是有符号历史间隔，不是 setup 限制。READ 另列 0.60 mV 首达、峰值和清空。其他操作使用各模块事件表相邻边界，默认末窗 5 ps。不同模块窗口可重叠。
7. 图中不存在的信号不会通过名义延迟补齐。T1_TOPOLOGY 按网表静态支路计数，包括静默 CB。列尾与末级 CB 之间的路径逐条追踪。BVM_QB_EVENTS 的 merge_shared 表示共享节点，ARRAY_COLUMN_EVENTS 的行归属保持 UNKNOWN。L3 极值只是电流标记。

## 复算

在具有原始登记读取权限的 lab 工作树中，使用项目 Python，在本目录依次运行以下命令。仅生成本地中间文件和全新输出目录，不调用 JoSIM。若更换提取算法，先在 sources.py 为 WORK 指定新的私有暂存目录，避免沿用已完成分片。

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -I -B sources.py
python3 -I -B extract.py
python3 -I -B merge.py /path/to/new-output
```

sources.py 校验登记摘要、冻结文件、原始摘要与时间轴，按 16384 行分块进行 round-trip 解析，以磁盘列缓存保留 float64 样点。extract.py 只读映射缓存，按登记分片，结束时再次核对原始摘要。merge.py 检查并合并分片。大表、缓存、原始波形及日志不随 Git 分发。

## 重叠与缺测

同一 DONE 同时出现在 Local 和 Result 视图时，仅取 Result 的操作边界。SAMPLE 的源状态可保持到下次本模块操作，Reducer 的公共节点和接收状态只取对应 ACCEPT 窗口。多活动段端口另列 first_peak 字段供定位，不对多候选峰建立唯一传输时差。逐窗有符号面积可含非零偏置和反向活动。CT_SELECTED_LINKS 只列有限几种已匹配的阶段关系，完整诊断见分类表。VOLTAGE_SEGMENTS 是从已核对的活动表展开，QA 的时差检查计数针对展开前的记录。
