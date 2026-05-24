def technical_indicator(table):
    # =======以下计算指标的公式，可以修改
    table['PRICE'] = (table['close'] - table['close'].shift(100)) / table['close'].shift(100)
    table['POS'] = (table['PRICE'] - table['PRICE'].rolling(100, min_periods=1).min()) / (table['PRICE'].rolling(100, min_periods=1).max() - table['PRICE'].rolling(100, min_periods=1).min())

    # =======以下计算交易信号，可以修改
    # 金叉死叉信号
    table.loc[(table['POS'].shift(1) < 80) & (table['close'] > 80), 'signal'] = 1  # 买入信号
    table.loc[(table['POS'].shift(1) > 20) & (table['close'] < 20), 'signal'] = 0  # 卖出信号

    return table
