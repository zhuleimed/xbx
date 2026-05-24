def technical_indicator(table):

    # =======以下计算指标的公式，可以修改
    table['EMA_SHORT'] = table['close'].ewm(span=9, adjust=False).mean()
    table['EMA_LONG'] = table['close'].ewm(span=26, adjust=False).mean()
    table['PO'] = (table['EMA_SHORT'] - table['EMA_LONG']) / (table['EMA_LONG'] * 100)


    # =======以下计算交易信号，可以修改
    # 金叉死叉信号
    table.loc[(table['PO'].shift(1) < 0) & (table['PO'] > 0), 'signal'] = 1  # 买入信号
    table.loc[(table['PO'].shift(1) > 0) & (table['PO'] < 0), 'signal'] = 0  # 卖出信号

    return table
