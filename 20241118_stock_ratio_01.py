# -*- coding: utf-8 -*-
import os
import pandas as pd
import datetime
import importlib
import sys
# 将下一级目录添加到系统路径
sys.path.append(os.path.join(os.getcwd(), './ratio_file'))

pd.set_option('expand_frame_repr', False)  # 当列太多时不换行
pd.set_option('display.max_rows', 5000)  # 最多显示数据的行数
# 设置不显示科学计数法，并保留两位小数
pd.set_option('display.float_format', '{:.2f}'.format)

# 1. 获取K线数据文件地址和名称
# 获取当前程序的地址
current_file = __file__
# 程序根目录地址，os.pardir：父目录
root_path = os.path.abspath(os.path.join(current_file, os.pardir, os.pardir))
# 输入数据目录地址
input_data_path = os.path.abspath(os.path.join(root_path, './data', 'input'))
# 输出数据目录地址
output_data_path = os.path.abspath(os.path.join(root_path, './data', 'output', 'ratio_file'))
# 因子文件目录地址
ratio_file_path = os.path.abspath(os.path.join(root_path, './code', 'ratio_file'))
# 日志文件目录地址
log_files_path = os.path.abspath(os.path.join(root_path, './data', 'log'))

# 获取因子文件目录下所有因子文件名
ratios_files_list = os.listdir(ratio_file_path)
ratios_list = [f.split('.py')[0] for f in ratios_files_list]

# 获取输入数据目录下的所有股票日K数据文件的文件路径
K_files_list = os.listdir(input_data_path)
# 剔除后缀不是'.csv'的文件，或者文件名包含'stock_basic_supermind'及'trade_date'
files_list = [f for f in K_files_list if '.csv' in f and not ('stock_basic_supermind' in f or 'trade_date' in f)]
files_list = [f.split('.csv')[0] for f in files_list]

# 2. 设置筛选股票规则
# 2.1 过滤科创、北交、创业板股票
files_list = [f for f in files_list if not (f.startswith('4') or f.startswith('688') or f.startswith('689') or f.startswith('8') or f.startswith('30'))]
files_list = [f.split('.csv')[0] for f in files_list]
# 2.2 过滤上市日期早于12个月的股票且未退市的股票
today = datetime.datetime.now()
one_year_ago = today - pd.DateOffset(months=12)
# 筛选出 'start_date' 早于12个月前的记录
df = pd.read_csv(os.path.join(input_data_path, 'stock_basic_supermind.csv'))
df['start_date'] = pd.to_datetime(df['start_date'])
result_filtered = df.loc[df['start_date'] < one_year_ago]
filtered_stocks = result_filtered['code'].to_list()
filtered_stocks = [f.split('.')[0] for f in filtered_stocks]

# 3. 设置回测周期
start_day = '2024-08-01'
end_day = '2024-11-15'
# 将字符串型日期转换为日期型日期
start_day = pd.to_datetime(start_day)
end_day = pd.to_datetime(end_day)

# 3. 合并筛选好的股票日线文件
stocks_list = []
for stock in files_list:
    if stock in filtered_stocks:
        stocks_list.append(stock)

for ratio in ratios_list:
    # 利用importlib.import_module函数，根据模块名导入模块
    ratio_module = importlib.import_module(ratio)


    # 初始化一个空的DataFrame来存储结果
    result_df = pd.DataFrame()
    for stock in stocks_list:
        # =====读入数据
        df = pd.read_csv('../data/input/' + stock + '.csv',parse_dates=['date'])
        df['date'] = pd.to_datetime(df['date'])
        # if df['isST'].iloc[-1] == 1:
        df['date'] = pd.to_datetime(df['date'])
        mask = (df['date'] >= start_day) & (df['date'] <= end_day)
        df = df.loc[mask]
        if (1 in df['isST'].values) or (df.empty):  # df.empty == True 即回测开始日期大于最后一行的日期
            print(stock)
            continue
        df['code'] = stock
        df = df[['date', 'code', 'open', 'high', 'low', 'close', 'pctChg']]
        df['pctChg'] = df['pctChg'] / 100
        df.sort_values('date', inplace=True)
        # df['date'] = pd.to_datetime(df['date'])
        # df = df.loc[(df['date'] >= start_day) & (df['date'] <= end_day)]
        df.reset_index(inplace=True, drop=True)  # 重新设置序号
        df.at[0, 'pctChg'] = (df.at[0, 'close'] - df.at[0, 'open']) / df.at[0, 'close'] # 因为是截断数据，第一行的涨跌幅要重新计算

        # =====产生买卖信号 1是买入，0是卖出，None是不操作
        df = ratio_module.technical_indicator(df)
        df = df[['date', 'code', 'open', 'high', 'low', 'close', 'pctChg', 'signal']]
        df.reset_index(inplace=True, drop=True) # 重新设置序号

        # =====由signal计算出实际的每天持有股票仓位
        # ===计算仓位
        # signal的计算运用了收盘价，是每天收盘之后产生的信号，到第二天的时候，仓位position才会改变。
        # 例如2009-11-17产生买入信号，2009-11-18仓位才会编变成1。满仓用1表示，空仓用0表示
        df['pos'] = df['signal'].shift()
        df['pos'] = df['pos'].ffill() # 用本行数据补全下面为空值的行，直到有数据为止
        df['pos'] = df['pos'].fillna(0)  # 将初始行数的position补全为0

        # ===涨跌停时不得买卖股票考虑进来
        # 实际上是找出涨跌停的时间段，这段时间不买卖，过了这段时间虽然没变信号但也是可以买卖的，推迟一段时间买卖
        # 找出开盘涨停的日期
        # 今天的开盘价相对于昨天的收盘价上涨了9.7%。为什么用9.7%？不用10%
        cond_cannot_buy = df['open'] > df['close'].shift(1) * 1.097
        # 将开盘涨停日、并且当天position为1时的'pos'设置为空值
        df.loc[cond_cannot_buy & (df['pos'] == 1), 'pos'] = None

        # 找出开盘跌停的日期
        # 今天的开盘价相对于昨天的收盘价下跌了9.7%
        cond_cannot_sell = df['open'] < df['close'].shift(1) * 0.903
        # 将开盘跌停日、并且当天position为0时的'pos'设置为空值
        df.loc[cond_cannot_sell & (df['pos'] == 0), 'pos'] = None

        # position为空的日期，不能买卖。position只能和前一个交易日保持一致。
        df['pos'] = df['pos'].ffill()

        # # =====简单计算
        # # 首先计算资金曲线每天的涨幅
        # # 当当天空仓时，pos为0，资产涨幅为0
        # # 当当天满仓时，pos为1，资产涨幅为股票本身的涨跌幅
        # df['equity_change'] = df['pctChg'] * df['pos']
        # # 根据每天的涨幅计算资金曲线
        # df['equity_curve'] = (df['equity_change'] + 1).cumprod() # 将当日收益率累乘
        #
        # # 但有致命问题，当天的涨跌应是当天收盘价减去开盘价再除以开盘价，但数据中的涨跌幅是当天的收盘价
        # # 减去昨天收盘价再除以昨天收盘价，所以要重新计算所有交易日的收益率来代替涨跌幅
        # df['daily_yield'] = (df['close'] - df['open']) / df['open']
        # # 重新计算资金曲线
        # df['equity_change_1'] = df['daily_yield'] * df['pos']
        # df['equity_curve_1'] = (df['equity_change_1'] + 1).cumprod()


        # =====计算实际资金曲线(实际方法)
        df = df[['date', 'code', 'open', 'high', 'low', 'close', 'pctChg', 'pos']]
        df.reset_index(inplace=True, drop=True)

        # ===设定参数
        initial_money = 1000000  # 初始资金，默认为1000000元
        slippage = 0.01  # 滑点，默认为0.01元
        c_rate = 5.0 / 10000  # 手续费，commission fees，默认为万分之5
        t_rate = 1.0 / 1000  # 印花税，tax，默认为千分之1
        position_pct = 0.99  # 可用资金比
        df.at[0, '手续费'] = 0.0  # 第一天未交易，手续费为0
        df.at[0, '印花税'] = 0.0  # 第一天未交易，印花税为0

        # ===第一天的情况
        df.at[0, 'hold_num'] = 0  # 持有股票数量，此处也可用loc，但是定位单个元素at效率更高。
        df.at[0, 'stock_value'] = 0  # 持仓股票市值
        df.at[0, 'actual_pos'] = 0  # 每日的实际仓位
        df.at[0, 'cash'] = initial_money  # 持有现金现金
        df.at[0, 'equity'] = initial_money  # 总资产 = 持仓股票市值 + 现金
        # print df[['date', 'open', 'pos', 'hold_num', 'stock_value', 'actual_pos', 'cash', 'equity']]

        # ===第一天之后每天的情况
        # 从第二行开始，逐行遍历，逐行计算
        for i in range(1, df.shape[0]):

            # 前一天持有的股票的数量
            hold_num = df.at[i - 1, 'hold_num']

            # 判断当天是否除权，若发生除权，需要调整hold_num
            # 若当天通过收盘价计算出的涨跌幅，和当天实际涨跌幅不同，说明当天发生了除权
            if abs((df.at[i, 'close'] / df.at[i-1, 'close'] - 1) - df.at[i, 'pctChg']) > 0.001:
                stock_value = df.at[i - 1, 'stock_value']
                # 交易所会公布除权之后的价格
                last_price = df.at[i, 'close'] / (df.at[i, 'pctChg'] + 1)
                hold_num = stock_value / last_price
                hold_num = int(hold_num)
                # if i > 1030:
                #     print stock_value, last_price, hold_num
                #     print df.iloc[1034:][['交易日期', '收盘价', '涨跌幅', 'pos', 'hold_num', 'cash', 'stock_value']]

            # 判断是否需要调整仓位：拿今天的仓位pos，和昨天的仓位pos进行比较，看是否相同
            # 需要调整仓位
            if df.at[i, 'pos'] != df.at[i - 1, 'pos']:

                # 对于需要调整到的仓位，需要买入多少股票
                # 昨天的总资产 * 今天的仓位 * 可用资金比 / 今天的收盘价，得到需要持有的股票数
                theory_num = df.at[i - 1, 'equity'] * df.at[i, 'pos'] * position_pct / df.at[i, 'open']

                # 对需要持有的股票数取整
                theory_num = int(theory_num)  # 向下取整数，向上取整会出现钱不够的情况

                # 将theory_num和昨天持有股票相比较，判断加仓还是减仓
                # 加仓
                if theory_num >= hold_num:
                    # 计算实际需要买入的股票数量
                    buy_num = theory_num - hold_num
                    # 买入股票只能整百，对buy_num进行向下取整百
                    buy_num = int(buy_num / 100) * 100


                    # 计算买入股票花去的现金
                    buy_cash = buy_num * (df.at[i, 'open'] + slippage)
                    # 计算买入股票花去的手续费，并保留2位小数
                    commission = round(buy_cash * c_rate, 2)
                    # 不足5元按5元收
                    if commission < 5 and commission != 0:
                        commission = 5
                    df.at[i, '手续费'] = commission
                    df.at[i, '印花税'] = 0.0

                    # 计算当天收盘时持有股票的数量和现金
                    df.at[i, 'hold_num'] = hold_num + buy_num  # 持有股票，昨天持有的股票，加上今天买入的股票
                    df.at[i, 'cash'] = df.at[i - 1, 'cash'] - buy_cash - commission  # 剩余现金
                    # print df[['交易日期', '开盘价', 'pos', 'hold_num', 'cash', '手续费']]
                    # exit()

                # 减仓
                else:
                    # 计算卖出股票数量，卖出股票可以不是整数，不需要取整百。
                    sell_num = hold_num - theory_num

                    # 计算卖出股票得到的现金
                    sell_cash = sell_num * (df.at[i, 'open'] - slippage)
                    # 计算手续费，不足5元按5元收，并保留2位小数
                    commission = round(max(sell_cash * c_rate, 5), 2)
                    df.at[i, '手续费'] = commission
                    # 计算印花税，保留2位小数。历史上有段时间，买入也会收取印花税
                    tax = round(sell_cash * t_rate, 2)
                    df.at[i, '印花税'] = tax

                    # 计算当天收盘时持有股票的数量和现金
                    df.at[i, 'hold_num'] = hold_num - sell_num  # 持有股票
                    df.at[i, 'cash'] = df.at[i - 1, 'cash'] + sell_cash - commission - tax  # 剩余现金
                    # print df.iloc[50:100][['交易日期', '开盘价', 'pos', 'hold_num', 'cash', '手续费', '印花税']]

            # 不需要调仓
            else:
                # 计算当天收盘时持有股票的数量和现金
                df.at[i, 'hold_num'] = hold_num  # 持有股票
                df.at[i, 'cash'] = df.at[i - 1, 'cash']  # 剩余现金。此处的cash可以乘以余额宝的收益率。
                # print df[['交易日期', 'pos', 'hold_num', 'cash']]

            # 以上的计算得到每天的hold_num和cash
            # 计算当天收盘时的各种资产数据
            df.at[i, 'stock_value'] = df.at[i, 'hold_num'] * df.at[i, 'close']  # 股票市值
            df.at[i, 'equity'] = df.at[i, 'cash'] + df.at[i, 'stock_value']  # 总资产
            df.at[i, 'actual_pos'] = df.at[i, 'stock_value'] / df.at[i, 'equity']  # 实际仓位

        # print df[['交易日期', 'pos', 'cash', 'stock_value', 'equity', 'actual_pos']]


        df = df[['date', 'close', 'pos', 'hold_num', 'cash', 'stock_value', 'equity', 'actual_pos', '手续费', '印花税']]
        # print(df)

        # print(df[['手续费', '印花税']].sum(), df.iloc[-1][['hold_num', 'equity']])
        sum_series = df[['手续费', '印花税']].sum()
        last_row_series = df.iloc[-1][['hold_num', 'equity']]
        combined_df = pd.DataFrame({
            '手续费': [sum_series['手续费']],
            '印花税': [sum_series['印花税']],
            'hold_num': [last_row_series['hold_num']],
            'equity': [last_row_series['equity']]
        })
        combined_df['code'] = stock
        combined_df['code'] = combined_df['code'].astype(str)
        combined_df['returns'] = (combined_df['equity'] - combined_df['手续费'] - combined_df['印花税'] - 1000000) / 1000000
        combined_df = combined_df[['code', 'equity', 'returns', 'hold_num', '手续费', '印花税']]
        result_df = pd.concat([result_df, combined_df], ignore_index=True)
        print(f'{stock}股票已计算完成。')

    # 将dataframe转换为csv文件保存
    today_date = datetime.date.today()
    file_path = os.path.join(output_data_path, 'zl_' + ratio + '_' + str(today_date) + '.csv')
    result_df.to_csv(file_path, index=False)
    print(f'{ratio}因子已计算完成。')

