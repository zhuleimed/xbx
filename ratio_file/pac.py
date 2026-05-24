def technical_indicator(table):
    # =======以下计算指标的公式，可以修改
    table['UPPER'] = table['high'].ewm(span=(20-1), adjust=False).mean()
    table['LOWER'] = table['low'].ewm(span=(20-1), adjust=False).mean()

    # =======以下计算交易信号，可以修改
    # 金叉死叉信号
    table.loc[(table['close'].shift(1) < table['UPPER'].shift(1)) & (table['close'] > table['UPPER']), 'signal'] = 1  # 买入信号
    table.loc[(table['close'].shift(1) > table['LOWER'].shift(1)) & (table['close'] < table['LOWER']), 'signal'] = 0  # 卖出信号

    return table
