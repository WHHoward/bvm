"""Small human-readable views of the machine-readable results."""
def render(out,t):
    lines=['# 电路时序 V1 · 候选标定与历史验证','',
           '基准 b40add4a。所有时间单位为 ps。Bias 为预测减观测，残差表反向。'
           'replay 是同集回代，conditional 只隔离接收、进位和误差参数，strict 还隔离阵列查找表。'
           '不以失效标签选取时间或参数。不判定物理安全。','']
    def table(title,rows,columns):
        lines.extend(['## '+title,'','| '+' | '.join(columns)+' |','|'+'---|'*len(columns)])
        for r in rows:
            def fmt(x):return str(round(x,4)) if isinstance(x,float) else str(x)
            lines.append('| '+' | '.join(fmt(r.get(k,'')) for k in columns)+' |')
        lines.append('')
    def select(name,**kw):
        return [r for r in t[name] if all(r.get(k)==v for k,v in kw.items())]
    lines+=['## 主要结果','',
            '同集回代的两种模式都匹配 665 个 Carry 峰，候选降低了平均偏差，但 TS08 Local A 3820 ps 的最差误差变大。'
            'V1 自主预测用经验间隔包络时，236 个本窗一致记录中有 56 个被标记，原始 V0 逐跳预算为 93 个。'
            '回放模式对应 54 和 46 个，提示数上升。','',
            '严格按 LONG10 训练后向 LONG9 迁移，经验到达区间覆盖率约 60.4%。反向有 13 个 COUNT 不支持，'
            '包括 A5 LONG10 1520 ps。不能将支持子集中的零漏报解释为全部已知偏差均能在独立验证中被识别。','',
            'TS07 1880 ps 的关键父链为 8 跳，Mode B 末次 J1 为 2052.50 ps，就绪估计为 2057.50 ps。'
            'U2 最晚上界为 2063.71 ps。固定预算及经验包络的 READ 提示更少，但这不保证区间足够保守。','']
    table('同样本比较',t['V0_V1_COMPARISON'],
          'fold mode kind V0_n V1_n common V0_bias V1_bias V0_mae V1_mae V0_max_abs V1_max_abs'.split())
    table('上游与本地有符号误差',
          select('ERROR_COMPONENTS',fold='replay',mode='A',stage='CB_NEXT_CB'),
          'version bit n upstream local total'.split())
    lines+=['这里的 bit 是源位。表中只统计可按父事件和触发顺序对齐的子集。CB 输入到下一位 CB 输入已经包含接收和进位。','']
    table('Carry 区间与迁移',select('VALIDATION_SUMMARY',version='V1',mode='B',kind='Carry'),
          'fold policy n coverage mean_width fallbacks'.split())
    table('末次 J1、保护余量与状态带',select('BAND_COVERAGE',version='V1',mode='B'),
          'fold policy n before_guard_coverage guarded_coverage mean_width upper_contains'.split())
    lines+=['保护前后覆盖率均以历史状态带为参考。加保护余量会平移上下界。upper_contains 仅统计上界未早于状态带的比例。'
            '这些数不能替代实测最小 setup。','']
    table('跨支路筛查',select('RISK_MATRIX',limit=8),
          'fold version mode basis policy correct_no_flag correct_flag failure_flag failure_no_flag unknown read_flags'.split())
    table('本窗偏差与关键窗口',select('KEY_CASES',fold='replay',version='V1'),
          'case module start mode initial local_target observed hops last_J1 ready U2_hi U2_read_margin U2_pairs'.split())
    table('最长 COUNT 相对源时刻',t['SCHEMES'],
          'case version mode observed predicted last_J1 error actual_slowest predicted_slowest same_slowest'.split())
    lines+=['## 边界与解释','',
        'B0 使用完整组合。低位接收与 J1 到 CB 分开。B0 内部和高位的未测结保留代理。'
        'CT 六级对照不支持任意深度的 J11 路由拟合。SHIFT 诊断不参与 COUNT 标定。','',
        '同集误差下降不保证尾部改善。重点复核 WORST.csv 的 TS08 窗口、严格留出未覆盖掩码以及跨族区间覆盖率。'
        'TS08 的最慢窗口定位与历史不一致。严格留出中缺失的窗口不进入可配对事件统计。'
        'MISSES.csv 只列能判断且未标记的偏差，UNKNOWN 见 UNSUPPORTED_CASES.csv。','',
        '大表与本报告在服务器同一目录。参数候选不替代 V0。physical_review=PENDING。']
    (out/'VALIDATION_REPORT.md').write_text('\n'.join(lines)+'\n')
