def technical_indicator(table):

    # =======以下计算指标的公式，可以修改
    table['MA'] = table['close'].rolling(20, min_periods=1).mean()
    table['REF'] = table['MA'].shift(11)
    table['DPO'] = table['close'] - table['REF']


    # =======以下计算交易信号，可以修改
    # 金叉死叉信号
    table.loc[(table['DPO'].shift(1) < 0) & (table['DPO'] > 0), 'signal'] = 1  # 买入信号
    table.loc[(table['DPO'].shift(1) > 0) & (table['DPO'] < 0), 'signal'] = 0  # 卖出信号

    return table
