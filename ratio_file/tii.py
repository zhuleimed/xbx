def technical_indicator(table):

    # =======以下计算指标的公式，可以修改
    table['CLOSE_MA'] = table['close'].rolling(40, min_periods=1).mean()
    table['DEV'] = table['close'] - table['CLOSE_MA']
    table.loc[table['DEV'] > 0, 'DEVPOS'] = table['DEV']
    table.loc[table['DEV'] < 0, 'DEVPOS'] = 0
    table.loc[table['DEV'] < 0, 'DEVNEG'] = table['DEV'] * (-1)
    table.loc[table['DEV'] > 0, 'DEVNEG'] = 0
    table['SUMPOS'] = table['DEVPOS'].rolling(21, min_periods=1).sum()
    table['SUMNEG'] = table['DEVNEG'].rolling(21, min_periods=1).sum()
    table['TII'] = 100 * table['SUMPOS'] / (table['SUMPOS'] + table['SUMNEG'])
    table['TII_SIGNAL'] = table['TII'].ewm(span=9, adjust=False).mean()


    # =======以下计算交易信号，可以修改
    # 金叉死叉信号
    table.loc[(table['TII'].shift(1) < table['TII_SIGNAL'].shift(1)) & (table['TII'] > table['TII_SIGNAL']), 'signal'] = 1  # 买入信号
    table.loc[(table['TII'].shift(1) > table['TII_SIGNAL'].shift(1)) & (table['TII'] < table['TII_SIGNAL']), 'signal'] = 0  # 卖出信号

    return table
