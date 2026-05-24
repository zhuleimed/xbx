def technical_indicator(table):
    # =======以下计算指标的公式，可以修改
    table['T1'] = table['close'].ewm(span=20, adjust=False).mean() * (1 + 0.5) - \
                  table['close'].ewm(span=20, adjust=False).mean().ewm(span=20, adjust=False).mean() * 0.5
    table['T2'] = table['T1'].ewm(span=20, adjust=False).mean() * (1 + 0.5) - \
                  table['T1'].ewm(span=20, adjust=False).mean().ewm(span=20, adjust=False).mean() * 0.5
    table['T3'] = table['T2'].ewm(span=20, adjust=False).mean() * (1 + 0.5) - \
                  table['T2'].ewm(span=20, adjust=False).mean().ewm(span=20, adjust=False).mean() * 0.5


    # =======以下计算交易信号，可以修改
    # 金叉死叉信号
    table.loc[(table['close'].shift(1) < table['T3'].shift(1)) & (table['close'] > table['T3']), 'signal'] = 1  # 买入信号
    table.loc[(table['close'].shift(1) > table['T3'].shift(1)) & (table['close'] < table['T3']), 'signal'] = 0  # 卖出信号

    return table
