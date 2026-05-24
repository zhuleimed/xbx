#!/usr/bin/env python
# -*- coding:utf-8 -*-
# Author:Zhu Lei
import os
import pandas as pd
import datetime

# 1. 获取K线数据文件地址和名称
# 获取当前程序的地址
current_file = __file__
# 程序根目录地址，os.pardir：父目录
root_path = os.path.abspath(os.path.join(current_file, os.pardir, os.pardir))
# 统计数据存放目录地址
input_data_path = os.path.abspath(os.path.join(root_path, './data', 'output', 'ratio_file'))
# 输出数据目录地址
output_data_path = os.path.abspath(os.path.join(root_path, './data', 'output', 'ratio_file', 'result'))
# 日志文件目录地址
log_files_path = os.path.abspath(os.path.join(root_path, './data', 'log'))

# 获取输入数据目录下的所有股票日K数据文件的文件路径
ratio_files_list = os.listdir(input_data_path)
# 剔除后缀不是'.csv'的文件，或者文件名包含'stock_basic_supermind'及'trade_date'
ratio_file_list = [f for f in ratio_files_list if '.csv' in f]
ratios_list = [f.split('.csv')[0] for f in ratio_file_list]
ratios_list = [f.split('_')[1] for f in ratios_list]
# print(ratio_file_list, ratios_list)

# 2. 读取因子文件数据

ratio_incomes = {}
for ratio_file in ratio_file_list:
    # ratio_incomes = {}
    ratio = ratio_file.split('_')[1]
    # =====读入数据且按收益率由大到小排序
    df = pd.read_csv(os.path.join(input_data_path, ratio_file), parse_dates=['code'])
    df = df.sort_values(by='returns', ascending=False)
    df.reset_index(inplace=True, drop=True)
    # =====从前往后取最大收益率的30个股票代码
    code_list = df.head(30)['code'].tolist()
    code_list = ['sz.' + stock if stock[0] == '0' else 'sh.' + stock for stock in code_list]  # 加上沪深代码
    code_list_str = "'" + "','".join(code_list) + "'"  # 每个代码加上单引号
    ratio_incomes[ratio] = code_list_str
    # ratio_incomes_list.append(ratio_incomes)


# 3. 将所有因子收益最高的股票代码保存为csv文件
df_incomes = pd.DataFrame(ratio_incomes, index=[0]) # 必须指定索引
df_incomes = df_incomes.T  # 横置
today_date = datetime.date.today()
result_file = os.path.join(output_data_path, 'total_ratios_max_incomes_' + str(datetime.date.today()) + '.csv')
df_incomes.to_csv(result_file)
