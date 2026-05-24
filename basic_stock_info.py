#!/usr/bin/env python
# -*- coding:utf-8 -*-
# Author:Zhu Lei
import os
import baostock as bs
import pandas as pd
import datetime

# 登陆系统
lg = bs.login()
# 显示登陆返回信息
print('login respond error_code:' + lg.error_code)
print('login respond  error_msg:' + lg.error_msg)

# 获取证券基本资料
rs = bs.query_stock_basic()
# rs = bs.query_stock_basic(code_name="浦发银行")  # 支持模糊查询
print('query_stock_basic respond error_code:' + rs.error_code)
print('query_stock_basic respond  error_msg:' + rs.error_msg)

# 打印结果集
data_list = []
while (rs.error_code == '0') & rs.next():
    # 获取一条记录，将记录合并在一起
    data_list.append(rs.get_row_data())
result = pd.DataFrame(data_list, columns=rs.fields)
# 1.只选择深市及沪市的股票，且为未退市股票
# 创建布尔索引，筛选以'sh'或'sz'开头的元素,'type'为1是股票，'status'为1是未退市
mask = (result['code'].str.startswith('sh') | result['code'].str.startswith('sz')) & (result['type'] == '1') & (
            result['status'] == '1')
# 使用布尔索引过滤 DataFrame
result_filtered = result[mask]
# 将'ipoDate'列的日期转换为日期型日期
result_filtered.loc[:, 'ipoDate'] = pd.to_datetime(result_filtered['ipoDate'])
# 2. 选择上市日期早于12个月的股票
today = datetime.datetime.now()
one_year_ago = today - pd.DateOffset(months=12)
# 筛选出 'ipoDate' 早于12个月前的记录
filtered_result = result_filtered.loc[result_filtered['ipoDate'] < one_year_ago]

# 将初筛股票结果保存
# 获取当前程序的地址
current_file = __file__
# 程序根目录地址，os.pardir：父目录
root_path = os.path.abspath(os.path.join(current_file, os.pardir, os.pardir))
# 输入数据目录地址
input_data_path = os.path.abspath(os.path.join(root_path, 'data', 'input'))
# 结果集输出到csv文件
result_filtered.to_csv(input_data_path + "/stock_basic_baostock.csv", encoding="utf8", index=False)

# 登出系统
bs.logout()

if __name__ == "__main__":
    pass
