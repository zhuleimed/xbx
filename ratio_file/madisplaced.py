def technical_indicator(table):

    # =======以下计算指标的公式，可以修改
    table['MA_CLOSE'] = table['close'].rolling(20, min_periods=1).mean()
    table['MADisplaced'] = table['MA_CLOSE'].shift(10)


    # =======以下计算交易信号，可以修改
    # 金叉死叉信号
    table.loc[(table['close'].shift(1) < table['MADisplaced'].shift(1)) & (table['close'] > table['MADisplaced']), 'signal'] = 1  # 买入信号
    table.loc[(table['close'].shift(1) > table['MADisplaced'].shift(1)) & (table['close'] < table['MADisplaced']), 'signal'] = 0  # 卖出信号

    return table
