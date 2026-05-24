#!/usr/bin/env python
# -*- coding:utf-8 -*-
# Author:Zhu Lei
import os
# import basic_stock_info
import pandas as pd

# 1. 获取K线数据文件地址和名称
# 获取当前程序的地址
current_file = __file__
# 程序根目录地址，os.pardir：父目录
root_path = os.path.abspath(os.path.join(current_file, os.pardir, os.pardir))
# 输入数据目录地址
input_data_path = os.path.abspath(os.path.join(root_path, './data', 'input'))
# 输出数据目录地址
output_data_path = os.path.abspath(os.path.join(root_path, './data', 'output'))
# 日志文件目录地址
log_files_path = os.path.abspath(os.path.join(root_path, './data', 'log'))

# 获取输入数据目录下的所有股票日K数据文件的文件路径
K_files_list = os.listdir(input_data_path)
# 剔除后缀不是'.csv'的文件，或者文件名包含'stock_basic_supermind'及'trade_date'
files_list = [f for f in K_files_list if '.csv' in f and not ('stock_basic_supermind' in f or 'trade_date' in f or 'stock_basic_baostock' in f)]

# 2. 设置筛选股票规则
# 2.1 过滤科创、北交、创业板股票
files_list = [f for f in files_list if not (f.startswith('4') or f.startswith('688') or f.startswith('689') or f.startswith('8') or f.startswith('30'))]
files_list = [f.split('.csv')[0] for f in files_list]
# 2.2 过滤上市日期早于12个月的股票且未退市的股票
# filtered_stocks = basic_stock_info.result_filtered['code'].to_list()
# filtered_stocks = [f.split('.')[1] for f in filtered_stocks]

# 3. 合并筛选好的股票日线文件
# stocks_list = []
# for stock in files_list:
#     if stock in filtered_stocks:
#         stocks_list.append(stock)

for stock in files_list:
    # =====读入数据
    df = pd.read_csv('../data/input/' + stock + '.csv', parse_dates=['date'])
    df['date'] = pd.to_datetime(df['date'])
    df.reset_index(inplace=True, drop=True)
    if df['isST'].iloc[-1] == 1:
        print(f'{stock}是ST股票。')

