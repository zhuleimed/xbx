def technical_indicator(table):

    # =======以下计算指标的公式，可以修改
    table['BullPower'] = table['high'] - table['close'].ewm(span=20, adjust=False).mean()
    table['BearPower'] = table['low'] - table['close'].ewm(span=20, adjust=False).mean()



    # =======以下计算交易信号，可以修改
    # 金叉死叉信号
    table.loc[(table['BullPower'].shift(1) < 0) & (table['BullPower'] > 0), 'signal'] = 1  # 买入信号
    table.loc[(table['BearPower'].shift(1) > 0) & (table['BearPower'] < 0), 'signal'] = 0  # 卖出信号

    return table
