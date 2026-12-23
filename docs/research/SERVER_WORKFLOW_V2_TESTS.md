# 服务器工作流 V2 回归记录

2026-12-22，代码验收点 `4ccf3728`，相对 `8380c30b`。本记录描述本轮结果，无新增真实 BVM 求解。数值模拟器、网表、激励、器件、旧运行清单及旧 ZIP 均保持原样。

## 实测结果

|项目|证据与范围|
|---|---|
|原始证据|M207_T200 服务器 20261222_161807_kUoj0h 与 WSL 20261218_163437_jCOfvu 的 CSV 逐字节相同。504,114,774 字节，209,998 行 × 181 列，完整 SHA-256 见 [单次登记](../../research/run-index/M207_T200/20261222_161807_kUoj0h.json)。原检查器通过 19 份输入、求解器、绘图脚本、包含关系、调度和探针检查。|
|历史不变|WSL 的 M207_T200、SEQ900_540_T200、SEQ900_0_T200、M900_T180 各自重算 raw 摘要均与原 RUN_INDEX 相符。上述检查不升级任何物理状态。服务器上一轮原有 6 个交付文件摘要通过。|
|交互图|Windows 无头 Chromium 通过真实 SSH 本地转发读取已发布 HTML。T1、D²FF、Result、OUT 分别 10/10/10/11 轨、89,445/63,319/66,664/12,000 点每轨。4 页均实测鼠标悬停、缩放、平移和轴重置，未请求外部资源。|
|隔离|Windows 和服务器仅回环监听；正常退出与强制中断 SSH 均检查端口关闭。拒绝无会话路径、异常 Host、跨站、遍历、编码变体、POST、CSV、日志和 .env。未长时间等待 60 分钟空闲上限。|
|Research Bridge|原 18 项保留，12 个 WSL 根及 1 个单次授权的远端根。经现有隧道调用实验列表、文件列表、事件表、探针、QA、摘要、脱敏日志、波形信息、三类电流原始短窗、三表派生点、十位输出两页、rad 探针和 WSL 同名查询。2030.26 ps 十路 OUT 与原交付窗口逐列相等。|
|拒绝路径|实际隧道返回 SIGNAL_NOT_FOUND、OUT_OF_RANGE 和 FILE_NOT_AUTHORIZED。客户端注入 SSH 退出码 255 与超时，分别报告 REMOTE_UNAVAILABLE、REMOTE_TIMEOUT，未中断生产 SSH。授权关闭、链接、特殊文件、篡改、游标、重复列、越界、超预算、非授权运行和写操作均有拒绝测试。|
|普通流程|在 WSL 和服务器临时目录生成纯合成数字表；用复制 CSV 的替身替代求解器，调用原 run_full_state.sh、josim-plot2.py。生成 4 页、本地登记和可迁移索引，0 个 ZIP。指定窗口另画一页，原登记复核通过，错误路径与范围被拒绝。|
|按需归档|同一合成例显式写包后逐成员回读 37 个文件，校验 CRC、哈希和风险级别；重复归档及后改证据拒绝。真实 M207 只执行 46 个成员的 dry run。正式科学验收与独立审计没有启动。|
|新会话|服务器 codex-cli 0.179.0，在 active 和 M207 目录分别用 debug prompt-input 验证三类任务与四个本地技能路径。未让模型运行实验。|
|Git|服务器仓库恢复原 master 的 1,916 个提交及树图，保持部分克隆、稀疏检出和独立的历史工作树。Git 完整性检查通过。服务器直连 GitHub 超时；WSL 读原远端、WSL 经 Windows SSH 取服务器分支均实测。无 GitHub 推送或 master 合并。|

## 安全复验

在服务器 active 下用安装好的私有运行时运行。测试仅在临时目录生成自有数据，运行时禁止指向历史实验。test_workflow 使用合成数据、独立临时 Git 和替身程序，绝不调用真实求解器。

```bash
umask 077
export TMPDIR="$(cd ../v2-store/staging && pwd)"
export MKL_THREADING_LAYER=SEQUENTIAL MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
for t in test_vault test_reader test_lab_policy test_postprocess test_workflow; do
  ../python/bin/python3 -I -B "tools/bvm_v2/$t.py" || break
done
tools/bvm_v2/v2 verify M207_T200 20261222_161807_kUoj0h
```

Windows 桥主机的本地 MCP 集成检查使用现有 Bridge Python 环境，运行 `tools/bvm_v2/test_bridge.py <ResearchBridge目录> --live`。该测试要求本次单独授权仍有效。不应因测试失败自行重新授权、切换数据来源或重新求解。

## 2026-12-23 · A2 后处理对照

以 `459af4bd` 为基线。新旧两版对每个用例各计时三轮，使用校验过的独立副本。表内为各用例耗时中位数，包含 raw QA、全部默认图、图形 QA、隔离登记及回读、索引、隔离发布和同步前的文件复核。排除复制准备、求解、联网和实际 Git 推送。

| 用例 | 原流程 | 并行流程 |
| --- | ---: | ---: |
| A2_DOT8_MAX1800 | 60.18 s | 15.72 s |
| A2_DOT8_SEQ1107_990 | 117.81 s | 34.30 s |

原始文件摘要保持一致。新旧解析对照覆盖 283,399,350 个 float64 值，位模式全部相同。6 份派生状态 CSV 逐字节一致，9 张 HTML 仅替换随机 Plotly 元素 UUID 后逐字节一致。图组探针表补齐末列名称，数据行未改。机械 QA 的数值与判定相同，HTML 哈希按实际文件重新计算。独立测试确认错误时标、错误驱动、损坏的状态表和图页均被拒绝。并行会增加内存需求，实测时间也受存储负载影响。未运行真实仿真，未测求解加速。
