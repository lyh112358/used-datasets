#Normal_data_conducted.py
import glob
import hashlib
import math
import os
import time

import pandas as pd
import numpy as np
from datetime import datetime
import Calculate_method
from Func_offline_gradeinfo import computegrade
import hash


def is_valid_time_string(time_str):
    try:
        datetime.strptime(time_str, "%Y-%m-%d %H:%M:%S")
        return True
    except ValueError:
        return False


def hash_data(combined):
    if combined == 'nannan':
        return None
    hashed = hash.sha256_hash_string(combined)
    return hashed


def convert_time_to_seconds(time_str):
    minutes, seconds = time_str.split('分钟')
    seconds = seconds.replace('秒', '')
    total_seconds = int(minutes) * 60 + int(seconds)
    return total_seconds

def add_cumulative_homework_grade(df):
    """
    计算DataFrame中所有'作业成绩'列的总和，并添加到新列'作业总成绩'中。
    """
    # 找出所有包含'作业成绩'的列
    grade_cols = [col for col in df.columns if '作业成绩' in str(col)]
    
    if grade_cols:
        # 如果找到了成绩列，则计算它们的总和
        df['作业总成绩'] = df[grade_cols].sum(axis=1)
    else:
        # 如果没有成绩列，则总成绩为0
        df['作业总成绩'] = 0
        
    return df

names123456 = ['SID', '完成时间']
for i in range(1, 37):
    names123456.append(f'完成时间.{i}')
for i in range(37, 50):
    names123456.append(f'完成时间.{i}')
name0 = '提交时间'
names123456.append(name0)
names123456.append('作业成绩')
for i in range(1, 10):
    names123456.append(f'提交时间.{i}')
    names123456.append(f'作业成绩{i}')
names123456.append('grade')
names123456.append('grade_label')


names1 = ['SID', '完成时间']
for i in range(1, 11):
    names1.append(f'完成时间.{i}')
for i in range(37, 41):
    names1.append(f'完成时间.{i}')
name0 = '提交时间'
names1.append(name0)
names1.append('作业成绩')
for i in range(1, 2):
    names1.append(f'提交时间.{i}')
    names1.append(f'作业成绩{i}')
names1.append('grade')
names1.append('grade_label')

names2 = ['SID']
for i in range(11, 22):
    names2.append(f'完成时间.{i}')
for i in range(41, 44):
    names2.append(f'完成时间.{i}')
for i in range(2, 4):
    names2.append(f'提交时间.{i}')
    names2.append(f'作业成绩{i}')
names2.append('grade')
names2.append('grade_label')

names12 = ['SID', '完成时间']
for i in range(1, 22):
    names12.append(f'完成时间.{i}')
for i in range(37, 44):
    names12.append(f'完成时间.{i}')
name0 = '提交时间'
names12.append(name0)
names12.append('作业成绩')
for i in range(1, 4):
    names12.append(f'提交时间.{i}')
    names12.append(f'作业成绩{i}')
names12.append('grade')
names12.append('grade_label')

names3 = ['SID']
for i in range(22, 24):
    names3.append(f'完成时间.{i}')
for i in range(44, 45):
    names3.append(f'完成时间.{i}')
for i in range(4, 4):
    names3.append(f'提交时间.{i}')
    names3.append(f'作业成绩{i}')
names3.append('grade')
names3.append('grade_label')

names123 = ['SID', '完成时间']
for i in range(1, 24):
    names123.append(f'完成时间.{i}')
for i in range(37, 45):
    names123.append(f'完成时间.{i}')
name0 = '提交时间'
names123.append(name0)
names123.append('作业成绩')
for i in range(1, 4):
    names123.append(f'提交时间.{i}')
    names123.append(f'作业成绩{i}')
names123.append('grade')
names123.append('grade_label')

names23 = ['SID']
for i in range(10, 23):
    names23.append(f'完成时间.{i}')
for i in range(41, 45):
    names23.append(f'完成时间.{i}')
for i in range(2, 4):
    names23.append(f'提交时间.{i}')
    names23.append(f'作业成绩{i}')
names23.append('grade')
names23.append('grade_label')

names4 = ['SID']
for i in range(24, 28):
    names4.append(f'完成时间.{i}')
for i in range(45, 48):
    names4.append(f'完成时间.{i}')
for i in range(4, 8):
    names4.append(f'提交时间.{i}')
    names4.append(f'作业成绩{i}')
names4.append('grade')
names4.append('grade_label')

names1234 = ['SID', '完成时间']
for i in range(1, 28):
    names1234.append(f'完成时间.{i}')
for i in range(37, 48):
    names1234.append(f'完成时间.{i}')
name0 = '提交时间'
names1234.append(name0)
names1234.append('作业成绩')
for i in range(1, 8):
    names1234.append(f'提交时间.{i}')
    names1234.append(f'作业成绩{i}')
names1234.append('grade')
names1234.append('grade_label')

names34 = ['SID']
for i in range(22, 28):
    names34.append(f'完成时间.{i}')
for i in range(44, 48):
    names34.append(f'完成时间.{i}')
for i in range(4, 8):
    names34.append(f'提交时间.{i}')
    names34.append(f'作业成绩{i}')
names34.append('grade')
names34.append('grade_label')

names5 = ['SID']
for i in range(28, 37):
    names5.append(f'完成时间.{i}')
for i in range(48, 50):
    names5.append(f'完成时间.{i}')
for i in range(8, 10):
    names5.append(f'提交时间.{i}')
    names5.append(f'作业成绩{i}')
names5.append('grade')
names5.append('grade_label')

names12345 = ['SID', '完成时间']
for i in range(1, 37):
    names12345.append(f'完成时间.{i}')
for i in range(37, 50):
    names12345.append(f'完成时间.{i}')
name0 = '提交时间'
names12345.append(name0)
names12345.append('作业成绩')
for i in range(1, 10):
    names12345.append(f'提交时间.{i}')
    names12345.append(f'作业成绩{i}')
names12345.append('grade')
names12345.append('grade_label')

names45 = ['SID']
for i in range(24, 37):
    names45.append(f'完成时间.{i}')
for i in range(45, 50):
    names45.append(f'完成时间.{i}')
for i in range(4, 10):
    names45.append(f'提交时间.{i}')
    names45.append(f'作业成绩{i}')
names45.append('grade')
names45.append('grade_label')

names6 = ['SID']
for i in range(37, 37):
    names6.append(f'完成时间.{i}')
for i in range(50, 50):
    names6.append(f'完成时间.{i}')
for i in range(10, 10):
    names6.append(f'提交时间.{i}')
    names6.append(f'作业成绩{i}')
names6.append('grade')
names6.append('grade_label')    

names56 = ['SID']
for i in range(28, 37):
    names56.append(f'完成时间.{i}')
for i in range(48, 50):
    names56.append(f'完成时间.{i}')
for i in range(8, 10):
    names56.append(f'提交时间.{i}')
    names56.append(f'作业成绩{i}')
names56.append('grade')
names56.append('grade_label')

def cond_jointdata_MOOC(folder_path):
    folder_path += 'MOOC/'
    keys = ["学生综合完成情况", "任务点完成详情", "音视频观看详情", "作业统计"]
    frames = []
    grades = []
    class_count = 0  
    if '2020' in folder_path or '2021' in folder_path:
        if '2020' in folder_path:
            class_count = 202000
        else:
            class_count = 202100
    for file_name in os.listdir(folder_path):
        if file_name.endswith('.xlsx'):
            file_path = os.path.join(folder_path, file_name)
            class_count += 1  
            try:
                cla = pd.read_excel(file_path, sheet_name=None)
                print(f"Processing file: {file_name}")
                for key in keys:
                    if key == "学生综合完成情况":
                        cla[key].drop(['学习情况'], axis=1, inplace=True)
                        cla[key]['视频观看时长'] = cla[key]['视频观看时长'].fillna('').astype(str).str[:-2].astype(float)
                        cla[key]['任务点完成百分比'] = cla[key]['任务点完成百分比'].fillna('').astype(str).str[:-1].astype(float) / 100
                        cla[key]['课程视频进度'] = cla[key]['课程视频进度'].fillna('').astype(str).str.split('/', expand=True)[0].astype(
                            float) / 37
                        cla[key]['章节测验进度'] = cla[key]['章节测验进度'].fillna('').astype(str).str.split('/', expand=True)[0].astype(
                            float) / 13
                        cla[key]['任务完成数'] = cla[key]['任务完成数'].fillna('').astype(str).str.split('/', expand=True)[0].astype(
                            float) / 50

                    elif key == "任务点完成详情":
                        cla[key] = pd.read_excel(file_path, sheet_name="任务点完成详情", skiprows=2)
                        cla[key].dropna(axis=1, thresh=1, inplace=True)
                        cla[key].rename(columns={'Unnamed: 0': 'SID'}, inplace=True)

                        columns = list(cla[key].columns)
                        for i in range(1, len(columns)):
                            if "完成时间" not in columns[i]:
                                cla[key].drop(columns[i], axis=1, inplace=True) 
                            else:
                                cla[key][columns[i]] = pd.to_datetime(cla[key][columns[i]])

                    elif key == "音视频观看详情":
                        cla[key] = pd.read_excel(file_path, sheet_name="音视频观看详情", skiprows=2) 
                        cla[key].dropna(axis=1, thresh=1, inplace=True)  
                        cla[key].rename(columns={'Unnamed: 0': 'SID'}, inplace=True)        
                        cla[key].set_index('SID', inplace=True) 
                        columns = list(cla[key].columns)  

                        for i in range(len(columns)):
                            if "反刍比" in columns[i]:
                                cla[key][columns[i]] = cla[key][columns[i]].fillna('').astype(str).str[:-1].astype(
                                    float) / 100
                            elif "观看时长" in columns[i]:
                                cla[key][columns[i]] = cla[key][columns[i]].fillna('').astype(str).str[:-2].astype(
                                    float)

                        columns = list(cla[key].columns)
                        cla[key]['sum_ruminant'] = 0  
                        cla[key]['sum_video'] = 0

                        for i in range(len(columns)):
                            if "反刍比" in columns[i]:
                                cla[key]['sum_ruminant'] += cla[key][columns[i]]
                            elif "观看时长" in columns[i]:
                                cla[key]['sum_video'] += cla[key][columns[i]]

                        cla[key]['mean_ruminant'] = cla[key]['sum_ruminant'] / 37 
                        cla[key]['mean_video'] = cla[key]['sum_video'] / 37  

                    elif key == '作业统计':
                        cla[key] = pd.read_excel(file_path, sheet_name="作业统计", skiprows=1)  
                        cla[key].dropna(axis=1, thresh=1, inplace=True)
                        cla[key].rename(columns={'Unnamed: 0': 'SID'}, inplace=True)
                        cla[key].set_index('SID', inplace=True)

                        columns = list(cla[key].columns)
                        
                        # 仅保留与作业相关的 成绩, 状态, 提交时间 列
                        homework_cols = [col for col in columns if any(keyword in str(col) for keyword in ["成绩", "状态", "提交时间"])]
                        cla[key] = cla[key][homework_cols]

                        # 使用正则表达式确定作业的最大索引号 (例如, '成绩.9' 中的 9)
                        import re
                        max_suffix = 0
                        for col in cla[key].columns:
                            match = re.search(r'\.(\d+)$', str(col))
                            if match:
                                max_suffix = max(max_suffix, int(match.group(1)))

                        status_cols_to_drop = []
                        # 遍历每一个作业 (从 0 到最大索引号)
                        for i in range(max_suffix + 1):
                            # 根据索引构建列名 (i=0时没有后缀, i>0时有 .i 后缀)
                            suffix = f'.{i}' if i > 0 else ''
                            grade_col = f'成绩{suffix}'
                            status_col = f'状态{suffix}'
                            time_col = f'提交时间{suffix}'

                            # 确保成绩和状态列都存在
                            if grade_col in cla[key].columns and status_col in cla[key].columns:
                                # 1. 将成绩列中的空值填充为0.0
                                cla[key][grade_col].fillna(0.0, inplace=True)
                                # 2. 如果状态为 "未完成", 则将成绩赋值为 0.0
                                cla[key].loc[cla[key][status_col] == '未完成', grade_col] = 0.0
                                
                                # 3. 准备重命名成绩列为 "作业成绩x"
                                if i==0:
                                    new_grade_name=f'作业成绩'
                                else:
                                    new_grade_name = f'作业成绩{i}' # 作业从1开始编号
                                cla[key].rename(columns={grade_col: new_grade_name}, inplace=True)
                                
                                # 4. 记录状态列，以便后续统一删除
                                status_cols_to_drop.append(status_col)

                            # 转换提交时间列为datetime格式
                            if time_col in cla[key].columns:
                                cla[key][time_col] = pd.to_datetime(cla[key][time_col], errors='coerce')
                        
                        # 删除所有处理过的状态列
                        cla[key].drop(columns=status_cols_to_drop, inplace=True)

                class_merge = cla[keys[0]]

                for j in range(1, len(keys)):
                    class_merge = pd.merge(class_merge, cla[keys[j]], on='SID', suffixes=(keys[j - 1], keys[j]))
                if '2020' in folder_path or '2021' in folder_path:
                    class_merge['班级'] = class_count
                class_merge.dropna(axis=1, thresh=1, inplace=True)

                frames.append(class_merge)

                sheet = pd.read_excel(file_path, sheet_name=r'成绩详情')
                grade = pd.DataFrame()
                grade['SID'] = sheet['SID']
                grade['MOOCgrade'] = sheet['综合成绩']
                grade['章节测验grade'] = sheet['章节测验(10%)']
                grade['课程音视频grade'] = sheet['课程音视频(10%)']
                grade['作业grade'] = sheet['作业(60%)']
                grade['讨论grade'] = sheet['讨论(10%)']
                grade['课程互动grade'] = sheet['课程互动(10%)']
                new_order = ['SID', 'MOOCgrade', '课程音视频grade', '章节测验grade', '讨论grade'
                    , '作业grade', '课程互动grade']  
                grade = grade.reindex(columns=new_order)
                grades.append(grade)

            except Exception as e:
                print(f"Error processing file {file_name}: {e}")
    res = pd.concat(frames)
    res.fillna(0, inplace=True)
    res.set_index('SID', inplace=True)
    columns = list(res.columns)
    suml = res.shape[0]
    for j in range(1, len(columns)):
        if "时间" in columns[j]:
            a = []
            for i in range(0, suml):
                time_value = str(res.iloc[i][columns[j]])
                if is_valid_time_string(time_value):
                    a.append(pd.to_datetime(time_value).timestamp())
                else:
                    a.append(0)
            res[columns[j]] = a
    if '2020' in folder_path or '2021' in folder_path:
        column1 = '完成时间.1'
        column2 = '完成时间.36'
        data1 = res[column1].copy()
        data2 = res[column2].copy()

        res[column1] = data2
        res[column2] = data1
    grades = pd.concat(grades)
    grades.dropna(inplace=True)
    merged_res = res.merge(grades, on='SID', how='inner')
    return merged_res


def cond_jointdata_MOOC_22_23(folder_path):
    folder_path += 'MOOC/'
    keys = ["学生学习进度详情", "任务点完成详情", "音视频观看详情", "作业统计"]
    frames = []
    grades = []
    for file_name in os.listdir(folder_path):
        if file_name.endswith('.xlsx'):
            file_path = os.path.join(folder_path, file_name)

            try:
                cla = pd.read_excel(file_path, sheet_name=None)
                print(f"Processing file: {file_name}")
                for key in keys:
                    if key == "学生学习进度详情":
                        cla[key].drop(['学习情况'], axis=1, inplace=True)
                        cla[key]['视频观看时长'] = cla[key]['视频观看时长'].fillna('').astype(str).str[:-2].astype(float)
                        cla[key]['任务点完成百分比'] = cla[key]['任务点完成百分比'].fillna('').astype(str).str[:-1].astype(float) / 100
                        cla[key]['课程视频进度'] = cla[key]['课程视频进度'].fillna('').astype(str).str.split('/', expand=True)[0].astype(
                            float) / 37
                        cla[key]['章节测验进度'] = cla[key]['章节测验进度'].fillna('').astype(str).str.split('/', expand=True)[0].astype(
                            float) / 13
                        cla[key]['任务完成数'] = cla[key]['任务完成数'].fillna('').astype(str).str.split('/', expand=True)[0].astype(
                            float) / 50
                    elif key == "任务点完成详情":
                        cla[key] = pd.read_excel(file_path, sheet_name=key, skiprows=2)
                        cla[key].dropna(axis=1, thresh=1, inplace=True)
                        cla[key].rename(columns={'Unnamed: 0': 'SID'}, inplace=True)
                        columns = list(cla[key].columns)
                        for i in range(1, len(columns)):
                            if "完成时间" not in columns[i]:
                                cla[key].drop(columns[i], axis=1, inplace=True)
                            else:
                                cla[key][columns[i]] = pd.to_datetime(cla[key][columns[i]])
                    elif key == "音视频观看详情":
                        cla[key] = pd.read_excel(file_path, sheet_name=key, skiprows=2)
                        cla[key].dropna(axis=1, thresh=1, inplace=True)
                        cla[key].rename(columns={'Unnamed: 0': 'SID'}, inplace=True)
                        cla[key].set_index('SID', inplace=True)
                        columns = list(cla[key].columns)
                        for i in range(len(columns)):
                            if "反刍比" in columns[i]:
                                cla[key][columns[i]] = cla[key][columns[i]].fillna('').astype(str).str[:-1].astype(
                                    float) / 100
                            elif "观看时长" in columns[i]:
                                cla[key][columns[i]] = cla[key][columns[i]].fillna('').astype(str).str[:-2].astype(
                                    float)
                        columns = list(cla[key].columns)
                        cla[key]['sum_ruminant'] = 0
                        cla[key]['sum_video'] = 0
                        for i in range(len(columns)):
                            if "反刍比" in columns[i]:
                                cla[key]['sum_ruminant'] += cla[key][columns[i]]
                            elif "观看时长" in columns[i]:
                                cla[key]['sum_video'] += cla[key][columns[i]]
                        cla[key]['mean_ruminant'] = cla[key]['sum_ruminant'] / 37
                        cla[key]['mean_video'] = cla[key]['sum_video'] / 37
                    elif key == '作业统计':
                        cla[key] = pd.read_excel(file_path, sheet_name="作业统计", skiprows=1)  
                        cla[key].dropna(axis=1, thresh=1, inplace=True)
                        cla[key].rename(columns={'Unnamed: 0': 'SID'}, inplace=True)
                        cla[key].set_index('SID', inplace=True)

                        columns = list(cla[key].columns)
                        
                        # 仅保留与作业相关的 成绩, 状态, 提交时间 列
                        homework_cols = [col for col in columns if any(keyword in str(col) for keyword in ["成绩", "状态", "提交时间"])]
                        cla[key] = cla[key][homework_cols]

                        # 使用正则表达式确定作业的最大索引号 (例如, '成绩.9' 中的 9)
                        import re
                        max_suffix = 0
                        for col in cla[key].columns:
                            match = re.search(r'\.(\d+)$', str(col))
                            if match:
                                max_suffix = max(max_suffix, int(match.group(1)))

                        status_cols_to_drop = []
                        # 遍历每一个作业 (从 0 到最大索引号)
                        for i in range(max_suffix + 1):
                            # 根据索引构建列名 (i=0时没有后缀, i>0时有 .i 后缀)
                            suffix = f'.{i}' if i > 0 else ''
                            grade_col = f'成绩{suffix}'
                            status_col = f'状态{suffix}'
                            time_col = f'提交时间{suffix}'

                            # 确保成绩和状态列都存在
                            if grade_col in cla[key].columns and status_col in cla[key].columns:
                                # 1. 将成绩列中的空值填充为0.0
                                cla[key][grade_col].fillna(0.0, inplace=True)
                                # 2. 如果状态为 "未完成", 则将成绩赋值为 0.0
                                cla[key].loc[cla[key][status_col] == '未完成', grade_col] = 0.0
                                
                                # 3. 准备重命名成绩列为 "作业成绩x"
                                if i==0:
                                    new_grade_name=f'作业成绩'
                                else:
                                    new_grade_name = f'作业成绩{i}' # 作业从1开始编号
                                cla[key].rename(columns={grade_col: new_grade_name}, inplace=True)
                                
                                # 4. 记录状态列，以便后续统一删除
                                status_cols_to_drop.append(status_col)

                            # 转换提交时间列为datetime格式
                            if time_col in cla[key].columns:
                                cla[key][time_col] = pd.to_datetime(cla[key][time_col], errors='coerce')
                        
                        # 删除所有处理过的状态列
                        cla[key].drop(columns=status_cols_to_drop, inplace=True)

                class_merge = cla[keys[0]]

                for j in range(1, len(keys)):
                    class_merge = pd.merge(class_merge, cla[keys[j]], on='SID', suffixes=(keys[j - 1], keys[j]))
                class_merge.dropna(axis=1, thresh=1, inplace=True)

                frames.append(class_merge)

                sheet = pd.read_excel(file_path, sheet_name=r'综合成绩')
                grade = pd.DataFrame()
                grade['SID'] = sheet['SID']
                grade['MOOCgrade'] = sheet['综合成绩']
                grade['章节测验grade'] = sheet['章节测验(10%)']
                grade['课程音视频grade'] = sheet['课程音视频(10%)']
                grade['作业grade'] = sheet['作业(60%)']
                grade['讨论grade'] = sheet['讨论(10%)']
                grade['课程互动grade'] = sheet['课程互动(10%)']
                new_order = ['SID', 'MOOCgrade', '课程音视频grade', '章节测验grade', '讨论grade'
                    , '作业grade', '课程互动grade'] 
                grade = grade.reindex(columns=new_order)
                grades.append(grade)

            except Exception as e:
                print(f"Error processing file {file_name}: {e}")
    res = pd.concat(frames)
    res.fillna(0, inplace=True)
    res.set_index('SID', inplace=True)
    columns = list(res.columns)
    suml = res.shape[0]
    for j in range(1, len(columns)):
        if "时间" in columns[j]:
            a = []
            for i in range(0, suml):
                time_value = str(res.iloc[i][columns[j]])
                if is_valid_time_string(time_value):
                    a.append(pd.to_datetime(time_value).timestamp())
                else:
                    a.append(0)
            res[columns[j]] = a
    if '2022' in folder_path or '2023' in folder_path:
        column1 = '完成时间.1'
        column2 = '完成时间.36'
        data1 = res[column1].copy()
        data2 = res[column2].copy()
        res[column1] = data2
        res[column2] = data1
    grades = pd.concat(grades)
    grades.dropna(inplace=True)
    res = res.drop(
        columns=[col for col in res.columns if '开始时间' in col or '结束时间' 
                 in col or 'Unnamed' in col or col in ['学校', '院系', '专业', '班级']])
    merged_res = res.merge(grades, on='SID', how='inner')
    return merged_res


def cond_jointdata_sumgrade_and_offline(cla_mooc, folder_path):
    folder_path += 'offline/'
    frames = []
    grades = []
    neednames = ["SID", '考试学生总用时含罚时', '学生排名', '考试应试人数']
    for file_name in os.listdir(folder_path):
        if file_name.endswith('.xlsx'):
            file_path = os.path.join(folder_path, file_name)
            if '2020' in folder_path:
                keys = ["第1次周考", "第2次周考", "第3次周考", "第4次周考", "期末考试"]  
            elif '2021' in folder_path:
                xls = pd.ExcelFile(file_path)
                keys = xls.sheet_names
            try:
                cla = pd.read_excel(file_path, sheet_name=None)
                print(f"Processing file: {file_name}")
                for key in keys:
                    cla[key] = pd.read_excel(file_path, sheet_name=key)
                    dropnames = [name for name in cla[key].columns if name not in neednames]
                    cla[key].drop(dropnames, axis=1, inplace=True)

                class_merge = cla[keys[0]]
                for j in range(1, len(keys)):
                    class_merge = pd.merge(class_merge, cla[keys[j]], on='SID', suffixes=(keys[j - 1], keys[j]))
                class_merge.dropna(axis=1, thresh=1, inplace=True)
                frames.append(class_merge)
                grade = pd.DataFrame()
                if '2020' in folder_path:
                    sheet1 = pd.read_excel(file_path, sheet_name=r'第' + str(2) + '次周考')
                    sheet2 = pd.read_excel(file_path, sheet_name=r'第' + str(3) + '次周考')
                    sheet3 = pd.read_excel(file_path, sheet_name=r'第' + str(4) + '次周考')
                    sheet = pd.read_excel(file_path, sheet_name='期末考试')
                elif '2021' in folder_path:
                    sheet1 = pd.read_excel(file_path, sheet_name=keys[0])
                    sheet2 = pd.read_excel(file_path, sheet_name=keys[1])
                    sheet3 = pd.read_excel(file_path, sheet_name=keys[2])
                    sheet = pd.read_excel(file_path, sheet_name=keys[3])

                merged = sheet1.merge(sheet2[['SID', '学生排名']], on='SID', suffixes=('', '_2')).merge(sheet3[['SID', '学生排名']], on='SID', suffixes=('', '_3'))

                merged['周考均次'] = merged[['学生排名', '学生排名_2', '学生排名_3']].mean(axis=1)
                grade['SID'] = sheet['SID']
                grade = grade.merge(merged[['SID', '周考均次']], on='SID', how='inner')
                grade['期末排名'] = sheet['学生排名']
                grade['考试应试人数'] = sheet['考试应试人数']
                finalgrade = []
                sum = grade.shape[0]
                for j in range(0, sum):
                    m = computegrade(grade['周考均次'][j], grade['期末排名'][j], grade['考试应试人数'][0])
                    finalgrade.append(m)
                grade['offlinegrade'] = pd.Series(finalgrade)
                print(grade.columns)
                new_order = ['SID', 'offlinegrade', '期末排名']
                grade = grade.reindex(columns=new_order)
                grades.append(grade)

            except Exception as e:
                print(f"Error processing file {file_name}: {e}")
    res = pd.concat(frames)
    if '2020' in folder_path:
        new_order = ['SID', '考试学生总用时含罚时第1次周考', '考试学生总用时含罚时第2次周考',
                     '考试学生总用时含罚时第3次周考',
                     '考试学生总用时含罚时第4次周考',
                     '考试学生总用时含罚时', '学生排名第1次周考', '学生排名第2次周考', '学生排名第3次周考',
                     '学生排名第4次周考',
                     '学生排名', '考试应试人数']
    elif '2021' in folder_path:
        column_name_mapping = {
            '考试应试人数期末考试': '考试应试人数',
            '考试学生总用时含罚时期末考试': '考试学生总用时含罚时',
            '学生排名期末考试': '学生排名'
        }
        res.rename(columns=column_name_mapping, inplace=True)
        new_order = ['SID', '考试学生总用时含罚时第1次周考', '考试学生总用时含罚时第2次周考',
                     '考试学生总用时含罚时第3次周考',
                     '考试学生总用时含罚时', '学生排名第1次周考', '学生排名第2次周考', '学生排名第3次周考',
                     '学生排名', '考试应试人数']
    res = res[new_order]
    res['test_label'] = (res['学生排名'] <= res['考试应试人数'] / 2).astype(int)
    res['test_grade'] = (res['考试应试人数'] - res['学生排名']) / (res['考试应试人数'] - 1)
    merged_clamooc = cla_mooc.merge(res, how='inner', on='SID')
    grades = pd.concat(grades)
    grades.dropna(inplace=True)
    merged_clamooc1 = merged_clamooc.merge(grades, how='inner', on='SID')
    merged_clamooc1['grade'] = merged_clamooc1['MOOCgrade'] * 0.4 + merged_clamooc1['offlinegrade']
    merged_clamooc1['grade_to01'] = merged_clamooc1['grade'] / 100
    rank = merged_clamooc1['grade'].rank(pct=True)
    merged_clamooc1['grade_label'] = (rank >= 0.5).astype(int)
    # 步骤 A: 找出所有原始的周考及期末考试用时列
    # 这个新条件可以同时捕获 "考试学生总用时含罚时" 和 "考试学生总用时含罚时第x次周考"
    source_cols = [col for col in merged_clamooc1.columns if '考试学生总用时含罚时' in col and '比例' not in col]
    
    # 步骤 B: 根据原始列名生成新的"比例"列名
    target_cols = [col.replace('总用时', '总用时比例') for col in source_cols]

    # 步骤 C: 计算用时比例并创建新列
    for src_col, tgt_col in zip(source_cols, target_cols):
        # 确保原始列存在
        if src_col in merged_clamooc1.columns:
            max_val = merged_clamooc1[src_col].max()
            # 计算比例: (当前值 / 本列最大值) * 100
            if max_val > 0:
                merged_clamooc1[tgt_col] = (merged_clamooc1[src_col] / max_val) * 100
            else:
                merged_clamooc1[tgt_col] = 0 # 如果最大值为0，则所有比例都为0

    # 步骤 D: 处理新比例列中的0值
    # 定义一个函数来处理每一行（即每一个学生）
    def handle_zero_proportions(row):
        # 检查该学生的所有考试用时比例是否都为0
        if (row == 0).all():
            # 如果都是0，则将所有比例都设为100
            return pd.Series(100, index=row.index)
        else:
            # 否则，计算非0比例的平均值
            non_zero_values = row[row > 0]
            # 如果存在非0值，才进行计算
            if not non_zero_values.empty:
                mean_val = non_zero_values.mean()
                # 仅将等于0的值替换为计算出的平均值
                return row.replace(0, mean_val)
            # 如果经过计算后仍然没有非0值（理论上不会发生），返回原样
            return row

    # 确保 target_cols 列表不为空再执行
    if target_cols:
         # 将处理逻辑应用到所有新的比例列上
         merged_clamooc1[target_cols] = merged_clamooc1[target_cols].apply(handle_zero_proportions, axis=1)
    return merged_clamooc1


def cond_jointdata_offline_22_23(cla_mooc, folder_path):
    folder_path += 'offline/'
    frames = []
    grades = []
    neednames = ["SID", '答题总用时', '排名', '考试应试人数']
    for file_name in os.listdir(folder_path):
        if file_name.endswith('.xlsx'):
            file_path = os.path.join(folder_path, file_name)
            if '2020' in folder_path:
                keys = ["第1次周考", "第2次周考", "第3次周考", "第4次周考", "期末考试"] 
            elif '2022' in folder_path or '2023' in folder_path:
                xls = pd.ExcelFile(file_path)
                keys = xls.sheet_names
            try:
                cla = pd.read_excel(file_path, sheet_name=None)
                print(f"Processing file: {file_name}")
                for key in keys:
                    cla[key] = pd.read_excel(file_path, sheet_name=key)
                    dropnames = [name for name in cla[key].columns if name not in neednames]
                    cla[key].drop(dropnames, axis=1, inplace=True)

                class_merge = cla[keys[0]]
                for j in range(1, len(keys)):
                    class_merge = pd.merge(class_merge, cla[keys[j]], on='SID', suffixes=(keys[j - 1], keys[j]))
                class_merge.dropna(axis=1, thresh=1, inplace=True)
                frames.append(class_merge)
                grade = pd.DataFrame()
                if '2020' in folder_path:
                    sheet1 = pd.read_excel(file_path, sheet_name=r'第' + str(2) + '次周考')
                    sheet2 = pd.read_excel(file_path, sheet_name=r'第' + str(3) + '次周考')
                    sheet3 = pd.read_excel(file_path, sheet_name=r'第' + str(4) + '次周考')
                    sheet = pd.read_excel(file_path, sheet_name='期末考试')
                elif '2022' in folder_path or '2023' in folder_path:
                    sheet1 = pd.read_excel(file_path, sheet_name=keys[0])
                    sheet2 = pd.read_excel(file_path, sheet_name=keys[1])
                    sheet3 = pd.read_excel(file_path, sheet_name=keys[2])
                    sheet = pd.read_excel(file_path, sheet_name=keys[3])
                merged = sheet1.merge(sheet2[['SID', '排名']], on='SID', suffixes=('', '_2')).merge(
                    sheet3[['SID', '排名']], on='SID', suffixes=('', '_3'))

                merged['周考均次'] = merged[['排名', '排名_2', '排名_3']].mean(axis=1)
                grade['SID'] = sheet['SID']
                grade = grade.merge(merged[['SID', '周考均次']], on='SID', how='inner')
                grade['期末排名'] = sheet['排名']
                grade['考试应试人数'] = sheet['考试应试人数']

                finalgrade = []
                sum = grade.shape[0]
                for j in range(0, sum):
                    m = computegrade(grade['周考均次'][j], grade['期末排名'][j], grade['考试应试人数'][0])
                    finalgrade.append(m)
                grade['offlinegrade'] = pd.Series(finalgrade)

                new_order = ['SID', 'offlinegrade', '期末排名']
                grade = grade.reindex(columns=new_order)
                grades.append(grade)

            except Exception as e:
                print(f"Error processing file {file_name}: {e}")
    res = pd.concat(frames)
    if '2020' in folder_path:
        new_order = ['SID', '考试学生总用时含罚时第1次周考', '考试学生总用时含罚时第2次周考',
                     '考试学生总用时含罚时第3次周考',
                     '考试学生总用时含罚时第4次周考',
                     '考试学生总用时含罚时', '学生排名第1次周考', '学生排名第2次周考', '学生排名第3次周考',
                     '学生排名第4次周考',
                     '学生排名', '考试应试人数']
    elif '2022' in folder_path or '2023' in folder_path:
        # print(res.columns)
        column_name_mapping = {
            '答题总用时第1次周考': '考试学生总用时含罚时第1次周考',
            '答题总用时第2次周考': '考试学生总用时含罚时第2次周考',
            '答题总用时第3次周考': '考试学生总用时含罚时第3次周考',
            '考试应试人数期末考试': '考试应试人数',
            '答题总用时期末考试': '考试学生总用时含罚时',
            '排名第1次周考': '学生排名第1次周考',
            '排名第2次周考': '学生排名第2次周考',
            '排名第3次周考': '学生排名第3次周考',
            '排名期末考试': '学生排名'
        }
        res.rename(columns=column_name_mapping, inplace=True)
        new_order = ['SID', '考试学生总用时含罚时第1次周考', '考试学生总用时含罚时第2次周考',
                     '考试学生总用时含罚时第3次周考',
                     '考试学生总用时含罚时', '学生排名第1次周考', '学生排名第2次周考', '学生排名第3次周考',
                     '学生排名', '考试应试人数']
    res = res[new_order]
    res['test_label'] = (res['学生排名'] <= res['考试应试人数'] / 2).astype(int)
    res['test_grade'] = (res['考试应试人数'] - res['学生排名']) / (res['考试应试人数'] - 1)
    merged_clamooc = cla_mooc.merge(res, how='inner', on='SID')
    grades = pd.concat(grades)
    grades.dropna(inplace=True)
    merged_clamooc1 = merged_clamooc.merge(grades, how='inner', on='SID')
    merged_clamooc1['grade'] = merged_clamooc1['MOOCgrade'] * 0.4 + merged_clamooc1['offlinegrade']
    merged_clamooc1['grade_to01'] = merged_clamooc1['grade'] / 100
    rank = merged_clamooc1['grade'].rank(pct=True)
    merged_clamooc1['grade_label'] = (rank >= 0.5).astype(int)
    # --- 开始修改 (新版) ---
    # 步骤 A: 找出所有原始的周考及期末考试用时列
    # 这个新条件可以同时捕获 "考试学生总用时含罚时" 和 "考试学生总用时含罚时第x次周考"
    source_cols = [col for col in merged_clamooc1.columns if '考试学生总用时含罚时' in col and '比例' not in col]
    
    # 步骤 B: 根据原始列名生成新的"比例"列名
    target_cols = [col.replace('总用时', '总用时比例') for col in source_cols]

    # 步骤 C: 计算用时比例并创建新列
    for src_col, tgt_col in zip(source_cols, target_cols):
        # 确保原始列存在
        if src_col in merged_clamooc1.columns:
            max_val = merged_clamooc1[src_col].max()
            # 计算比例: (当前值 / 本列最大值) * 100
            if max_val > 0:
                merged_clamooc1[tgt_col] = (merged_clamooc1[src_col] / max_val) * 100
            else:
                merged_clamooc1[tgt_col] = 0 # 如果最大值为0，则所有比例都为0

    # 步骤 D: 处理新比例列中的0值
    # 定义一个函数来处理每一行（即每一个学生）
    def handle_zero_proportions(row):
        # 检查该学生的所有考试用时比例是否都为0
        if (row == 0).all():
            # 如果都是0，则将所有比例都设为100
            return pd.Series(100, index=row.index)
        else:
            # 否则，计算非0比例的平均值
            non_zero_values = row[row > 0]
            # 如果存在非0值，才进行计算
            if not non_zero_values.empty:
                mean_val = non_zero_values.mean()
                # 仅将等于0的值替换为计算出的平均值
                return row.replace(0, mean_val)
            # 如果经过计算后仍然没有非0值（理论上不会发生），返回原样
            return row

    # 确保 target_cols 列表不为空再执行
    if target_cols:
         # 将处理逻辑应用到所有新的比例列上
         merged_clamooc1[target_cols] = merged_clamooc1[target_cols].apply(handle_zero_proportions, axis=1)
    # --- 结束修改 ---
    return merged_clamooc1


def cond_sumgrade_22_23(cla, folder_path):
    folder_path += 'finalgrade/'
    for file_name in os.listdir(folder_path):
        if file_name.endswith('.xlsx'):
            file_path = os.path.join(folder_path, file_name)
            df = pd.read_excel(file_path)
            print(df.columns)
            columns_to_modify = ['平时成绩', '实验成绩', '期末成绩', '总成绩']
            df.columns = [col + '_fg' if col in columns_to_modify else col for col in df.columns]
            print(df.columns)
            cla = cla.merge(df[['SID', '班级', '平时成绩_fg', '实验成绩_fg', '期末成绩_fg', '总成绩_fg']], on='SID', how='inner') 
    return cla


def cond_all_LELS_forCSSCI(cla, folder_path):
    cla_timeseries = cla.loc[:, names123456]
    cla = Calculate_method.calculate_LE(cla_timeseries, 38, 51, 61, cla)
    cla = Calculate_method.calculate_LS(cla_timeseries, 38, 51, 61, cla)
    print(folder_path)
    if '2020' in folder_path:
        nameoffline = ['SID', '考试学生总用时含罚时第1次周考', '考试学生总用时含罚时第2次周考',
                       '考试学生总用时含罚时第3次周考', '考试学生总用时含罚时第4次周考']
    else:
        nameoffline = ['SID', '考试学生总用时含罚时第1次周考', '考试学生总用时含罚时第2次周考',
                       '考试学生总用时含罚时第3次周考']
    cla_timeseries = cla.loc[:, nameoffline]
    if '2020' in folder_path:
        cla = Calculate_method.calculate_LE_offline(cla_timeseries, 5,
                                                    cla)
        cla = Calculate_method.calculate_LS_offline(cla_timeseries, 5, cla)
    else:
        cla = Calculate_method.calculate_LE_offline(cla_timeseries, 4, cla)
        cla = Calculate_method.calculate_LS_offline(cla_timeseries, 4, cla)
    cla = Calculate_method.Get_Fixed_Spearman_one_cohort(cla)
    cla = Calculate_method.Get_Fixed_Person_one_cohort(cla)
    return cla

def keep_only_new_features(df, keep_sid=True):
    # 第一步，去除同名重复列，保留最新版本
    df = df.loc[:, ~df.columns.duplicated(keep='last')]

    # 第二步，筛选你想要的特征列
    keep_cols = [
        c for c in df.columns
        if (keep_sid and c == "SID")
        or c.startswith("LE")
        or c.startswith("LS")
        
        or c.startswith("LAcc")   
        or c.startswith("RPI") 

        or "完成video.%" in c or "完成chapter.%" in c
        or "完成homework.%" in c or "完成all.%" in c
        or c == "grade_label"
    ]
    keep_cols = [c for c in keep_cols if c in df.columns]
    return df[keep_cols]

def cond_all_LELS_forTransfer_exp_v20(cla, folder_path):
    cla_timeseries = cla.loc[:, names123456]

    def process_dataframe(df):
        df_processed = df.copy()
        cols_to_process = df.columns[1:]
        if len(cols_to_process) == 0:
            print("there is no offline data to process")
            return df_processed
        processed_data = df_processed[cols_to_process].applymap(
            lambda x: (
                pd.to_numeric(x[0], errors='coerce')
                if isinstance(x, (list, pd.Series)) and len(x) > 0
                else pd.to_numeric(x, errors='coerce')
            )
        )
        valid_mask = (~processed_data.isna()) & (processed_data != 0)
        max_valid_values = processed_data.where(valid_mask).max().fillna(0)
        for col in cols_to_process:
            mask = processed_data[col].isna() | (processed_data[col] == 0)
            df_processed.loc[mask, col] = max_valid_values[col]
        return df_processed

    cla_timeseries = process_dataframe(cla_timeseries)
    cla = Calculate_method.calculate_LE(cla_timeseries, 38, 51, 61, cla)
    cla = Calculate_method.calculate_LS(cla_timeseries, 38, 51, 61, cla)
    print(folder_path)
    if '2020' in folder_path:
        nameoffline = ['SID', '考试学生总用时含罚时第1次周考', '考试学生总用时含罚时第2次周考',
                       '考试学生总用时含罚时第3次周考', '考试学生总用时含罚时第4次周考', '考试学生总用时含罚时']
    else:
        nameoffline = ['SID', '考试学生总用时含罚时第1次周考', '考试学生总用时含罚时第2次周考',
                       '考试学生总用时含罚时第3次周考', '考试学生总用时含罚时']
    cla_timeseries = cla.loc[:, nameoffline]
    cla_timeseries = process_dataframe(cla_timeseries)
    if '2020' in folder_path:
        cla = Calculate_method.calculate_LE_offline(cla_timeseries, 6,
                                                    cla)
        cla = Calculate_method.calculate_LS_offline(cla_timeseries, 6, cla)
    else:
        cla = Calculate_method.calculate_LE_offline(cla_timeseries, 5, cla)
        cla = Calculate_method.calculate_LS_offline(cla_timeseries, 5, cla)
    cla = Calculate_method.Get_Fixed_Spearman_one_cohort(cla)
    cla = Calculate_method.Get_Fixed_Person_one_cohort(cla)
    return cla

def merge_stage_copy(copy_df: pd.DataFrame, feat_df: pd.DataFrame) -> pd.DataFrame:
    # 右表要覆盖的列（除 SID）
    dup_cols = [c for c in feat_df.columns if c != 'SID' and c in copy_df.columns]
    # 先把左表中这些同名列删掉
    left = copy_df.drop(columns=dup_cols, errors='ignore')
    # 再合并；不会产生 _new，也不会出现重复列
    out = left.merge(feat_df, on='SID', how='left')
    return out

def cond_all_LELS_forJieduanxing_v20(cla_mooc, folder_path, Save_path):
    os.makedirs(Save_path, exist_ok=True)
    exam_cols_1_2 = ['SID', '考试学生总用时比例含罚时第1次周考', '考试学生总用时比例含罚时第2次周考']
    exam_cols_all = ['SID', '考试学生总用时比例含罚时第1次周考', '考试学生总用时比例含罚时第2次周考', '考试学生总用时比例含罚时第3次周考', '考试学生总用时比例含罚时第4次周考']

    # 过滤以确保只使用主DataFrame中存在的列
    exam_cols_1_2_exist = [c for c in exam_cols_1_2 if c in cla_mooc.columns]
    exam_cols_all_exist = [c for c in exam_cols_all if c in cla_mooc.columns]
    if '2020' in folder_path:
        date_str1 = '2020-10-15 23:59:59'
        date_str2 = '2020-10-31 23:59:59'
        date_str3 = '2020-11-15 23:59:59'
        date_str4 = '2020-11-30 23:59:59'
        date_str5 = '2020-12-15 23:59:59'
    elif '2021' in folder_path:
        date_str1 = '2021-10-15 23:59:59'
        date_str2 = '2021-10-31 23:59:59'
        date_str3 = '2021-11-15 23:59:59'
        date_str4 = '2021-11-30 23:59:59'
        date_str5 = '2021-12-15 23:59:59'
    elif '2022' in folder_path:
        date_str1 = '2022-10-15 23:59:59'
        date_str2 = '2022-10-31 23:59:59'
        date_str3 = '2022-11-15 23:59:59'
        date_str4 = '2022-11-30 23:59:59'
        date_str5 = '2022-12-15 23:59:59'
    elif '2023' in folder_path:
        date_str1 = '2023-10-15 23:59:59'
        date_str2 = '2023-10-31 23:59:59'
        date_str3 = '2023-11-15 23:59:59'
        date_str4 = '2023-11-30 23:59:59'
        date_str5 = '2023-12-15 23:59:59'
    date_time1 = datetime.strptime(date_str1, '%Y-%m-%d %H:%M:%S')
    date_time2 = datetime.strptime(date_str2, '%Y-%m-%d %H:%M:%S')
    date_time3 = datetime.strptime(date_str3, '%Y-%m-%d %H:%M:%S')
    date_time4 = datetime.strptime(date_str4, '%Y-%m-%d %H:%M:%S')
    date_time5 = datetime.strptime(date_str5, '%Y-%m-%d %H:%M:%S')
    timestamp1 = int(date_time1.timestamp())
    timestamp2 = int(date_time2.timestamp())
    timestamp3 = int(date_time3.timestamp())
    timestamp4 = int(date_time4.timestamp())
    timestamp5 = int(date_time5.timestamp())

    def ends_from_names(names):
    # 返回 (v_end, c_end, h_end) —— 传给 Calculate_method 的三个边界（半开区间右端）
        def idx_last(pred):
            idx = [i for i, c in enumerate(names) if pred(c)]
            return (max(idx) + 1) if idx else 1  # 至少返回 1（跳过 SID）

    # 视频列：完成时间 或 完成时间.1..36
        v_end = idx_last(lambda c: c.startswith('完成时间') and (c == '完成时间' or (c.startswith('完成时间.') and c.split('.')[-1].isdigit() and int(c.split('.')[-1]) <= 36)))
    # 章节列：完成时间.37..49
        c_end = idx_last(lambda c: c.startswith('完成时间.') and c.split('.')[-1].isdigit() and 37 <= int(c.split('.')[-1]) <= 49)
    # 作业列：提交时间 或 提交时间.1..*
        h_end = idx_last(lambda c: c.startswith('提交时间'))

    # 保证单调递增
        c_end = max(c_end, v_end)
        h_end = max(h_end, c_end)
        return v_end, c_end, h_end

    def add_completion_columns(df: pd.DataFrame, cutoff_ts: float, strict_scope=True):
        video_set = ['完成时间'] + [f'完成时间.{i}' for i in range(1, 37)]
        chapter_set = [f'完成时间.{i}' for i in range(37, 50)]
        homework_set = ['提交时间'] + [f'提交时间.{i}' for i in range(1, 100)]

    # 取交集或全集
        v_cols = [c for c in df.columns if c in video_set]
        if strict_scope:
        # 严格模式：仅保留实际存在于df的列（避免统计超前任务）
            c_cols = [c for c in df.columns if c in chapter_set]
        else:
        # 宽松模式：即便章节任务未出现，也固定13个空占位供later阶段统一计算
            c_cols = chapter_set
        h_cols = [c for c in df.columns if c in homework_set]
        cols = v_cols + c_cols + h_cols
        if not cols:
            return df

        df.loc[:, cols] = df.loc[:, cols].apply(pd.to_numeric, errors='coerce')

# # 仅保留大于 0 的数值（非法或空的为 NaN）
#         df.loc[:, cols] = df.loc[:, cols].where(df.loc[:, cols] > 0, np.nan)
# # 关键：仅保留(0, cutoff] 的合法时间，其他一律 NaN（未完成/未来）
#         df.loc[:, cols] = df.loc[:, cols].clip(upper=float(cutoff_ts))

#         v_cnt = df[v_cols].gt(0).sum(axis=1) if v_cols else 0
#         c_cnt = df[c_cols].gt(0).sum(axis=1) if [c for c in c_cols if c in df.columns] else 0
#         h_cnt = df[h_cols].gt(0).sum(axis=1) if h_cols else 0

    # 复制一份用于完成率计算（严格截止时间之前）
        valid_for_rate = df.loc[:, cols].where(
            (df.loc[:, cols] > 0) & (df.loc[:, cols] <= float(cutoff_ts))
        )

    # 计算完成率（严格截止时间前）
        v_cnt = valid_for_rate[v_cols].gt(0).sum(axis=1) if v_cols else 0
        c_cnt = valid_for_rate[c_cols].gt(0).sum(axis=1) if c_cols else 0
        h_cnt = valid_for_rate[h_cols].gt(0).sum(axis=1) if h_cols else 0

    # ----- 新增部分 -----
    # 对原数据进行“宽容钳位”：超期的时间钳至 cutoff_ts（仅用于输出）
        df.loc[:, cols] = df.loc[:, cols].clip(upper=float(cutoff_ts))
    # 关键：固定分母，避免跨阶段变动
        v_den, c_den, h_den = 37, 13, 10
        all_den = v_den + c_den + h_den

        df['完成video.%'] = v_cnt / v_den
        df['完成chapter.%'] = c_cnt / c_den
        df['完成homework.%'] = h_cnt / h_den
        df['完成all.%'] = (v_cnt + c_cnt + h_cnt) / all_den
        return df
    
    def attach_all_offline_times(df_stage: pd.DataFrame, cla_mooc: pd.DataFrame,bool_time) -> pd.DataFrame:
        if bool_time==5:
            offline_cols = [
        'SID',
        '考试学生总用时含罚时第1次周考',
        '考试学生总用时含罚时第2次周考',
        ]
        elif bool_time==6:
            offline_cols = [
        'SID',
        '考试学生总用时含罚时第3次周考',
        '考试学生总用时含罚时'
        ]
        elif bool_time==56:
            offline_cols = [
        'SID',
        '考试学生总用时含罚时第1次周考',
        '考试学生总用时含罚时第2次周考',
        '考试学生总用时含罚时第3次周考',
        '考试学生总用时含罚时'
        ]
        available_cols = [c for c in offline_cols if c in cla_mooc.columns]
        if not available_cols:
            return df_stage
        offline_df = cla_mooc[available_cols].copy()
    # === 重命名 ===
        if '考试学生总用时含罚时' in offline_df.columns:
            offline_df.rename(columns={'考试学生总用时含罚时': '考试学生总用时含罚时第4次周考'}, inplace=True)

        return df_stage.merge(offline_df, on='SID', how='left')

    # === 新增：全量计算一次离线 LE/LS，供各阶段复用 ===
    offline_candidates = [
        '考试学生总用时含罚时第1次周考',
        '考试学生总用时含罚时第2次周考',
        '考试学生总用时含罚时第3次周考',
        '考试学生总用时含罚时第4次周考',   # 2020 有
        '考试学生总用时含罚时'             # 期末（22/23 会有）
    ]
    off_cols = [c for c in offline_candidates if c in cla_mooc.columns]
    if len(off_cols) >= 1:
        cla_off_ts = cla_mooc[['SID'] + off_cols].copy()
        # size1 取列总数即可（含 SID）
        cla_mooc = Calculate_method.calculate_LE_offline(cla_off_ts, len(cla_off_ts.columns), cla_mooc)
        cla_mooc = Calculate_method.calculate_LS_offline(cla_off_ts, len(cla_off_ts.columns), cla_mooc)
    else:
        print("Warning: 未找到离线用时列，Fixed(withoffline) 可能无法生成")

    # === 新增：把 test_label 和离线 LE/LS 并入阶段 df，并计算 fixed 列 ===
    def attach_offline_and_fixed(df_stage: pd.DataFrame) -> pd.DataFrame:
        base_cols = ['SID', 'test_label', 'LE_score_off', 'LS_score_off']
        missing = [c for c in base_cols if c not in cla_mooc.columns]
        if missing:
            print("Warning: 缺少计算 Fixed 所需列，跳过：", missing)
            return df_stage
        df_stage = df_stage.merge(cla_mooc[base_cols], on='SID', how='left')
        df_stage = Calculate_method.Get_Fixed_Spearman_one_cohort(df_stage)
        df_stage = Calculate_method.Get_Fixed_Person_one_cohort(df_stage)
        return df_stage
    
        # 标准补全
# 标准补全：用于 LE/LS 输入的时序
    def process_dataframe_for_lels(df, timestamp_value=math.inf):
    # 仅处理时间序列列：包含“时间”的列（完成时间/提交时间）
        ts_cols = [c for c in df.columns if '时间' in c]
        if not ts_cols:
            return df

        out = df.copy()
    #     # 转为数值
    #     out.loc[:, ts_cols] = out.loc[:, ts_cols].apply(pd.to_numeric, errors='coerce')
    #    # 保留正数，其余设为 NaN
    #     out.loc[:, ts_cols] = out.loc[:, ts_cols].where(out.loc[:, ts_cols] > 0, np.nan)

    #     # 将超过截止时间的数值直接钳位为截止时间
    #     out.loc[:, ts_cols] = out.loc[:, ts_cols].clip(upper=float(timestamp_value))
    #     return out
        out.loc[:, ts_cols] = out.loc[:, ts_cols].apply(pd.to_numeric, errors='coerce')

    # 非正数置 NaN
        out.loc[:, ts_cols] = out.loc[:, ts_cols].where(out.loc[:, ts_cols] > 0, np.nan)

    # 超期时间钳为截止点（不再清零）
        out.loc[:, ts_cols] = out.loc[:, ts_cols].clip(upper=float(timestamp_value))
        return out
    
    cla1_mooc = cla_mooc.loc[:, names1]
    cla1_mooc_copy = cla1_mooc.copy(deep=True)

    # for index, row in cla1_mooc.iterrows():
    #     for col in cla1_mooc.columns[1:]:
    #         value = row[col][0] if isinstance(row[col], (list, pd.Series)) and len(row[col]) > 0 else row[col]
    #         if pd.isna(value) or value == 0 or value > timestamp1:
    #             cla1_mooc.at[index, col] = 0

    # tasks_completed_1 = (cla1_mooc.iloc[:, 1:12].notna()).sum(axis=1)
    # tasks_completed_2 = (cla1_mooc.iloc[:, 12:16].notna()).sum(axis=1)
    # tasks_completed_3 = (cla1_mooc.iloc[:, 16:18].notna()).sum(axis=1)
    # cla1_mooc['完成video.%'] = tasks_completed_1 / 11
    # cla1_mooc['完成chapter.%'] = tasks_completed_2 / 4
    # cla1_mooc['完成homework.%'] = tasks_completed_3 / 2
    # cla1_mooc['完成all.%'] = (tasks_completed_1 + tasks_completed_2 + tasks_completed_3) / 17

    cla1_mooc = add_completion_columns(cla1_mooc, cutoff_ts=timestamp1, strict_scope=True)
    cla1_mooc = process_dataframe_for_lels(cla1_mooc, timestamp_value=timestamp1)

    v_end, c_end, h_end = ends_from_names(names1) 
    cla1_mooc = Calculate_method.calculate_LE(cla1_mooc, v_end, c_end, h_end, cla1_mooc)
    cla1_mooc = Calculate_method.calculate_LS(cla1_mooc, v_end, c_end, h_end, cla1_mooc)
    cla1_mooc = Calculate_method.calculate_LAcc_RPI(cla1_mooc, v_end, c_end, h_end, cla1_mooc)

    cla1_mooc=attach_offline_and_fixed(cla1_mooc)
# 保留有标签的行，缺失填 0
    cla1_mooc = cla1_mooc.dropna(subset=['grade_label'])
    cla1_mooc = cla1_mooc.fillna(0)

# 保留所需特征列
    cla1_mooc = keep_only_new_features(cla1_mooc)

# 确定文件保存路径
    cla1_Save_path = os.path.join(Save_path, 'Jieduan1.csv')

# merge 避免覆盖
    cla1_mooc_copy = cla1_mooc_copy.merge(
        cla1_mooc, on="SID", how="left", suffixes=("", "_new")
    )
    cla1_mooc_copy.rename(
        columns={c: c.replace("_new", "") for c in cla1_mooc_copy.columns if c.endswith("_new")},
        inplace=True
    )

    # 写入 CSV
    cla1_mooc_copy = merge_stage_copy(cla1_mooc_copy, cla1_mooc)
    cla1_mooc_copy = add_cumulative_homework_grade(cla1_mooc_copy)
    cla1_mooc_copy.set_index('SID', inplace=True)
    cla1_mooc_copy.to_csv(cla1_Save_path)

    cla2_mooc = cla_mooc.loc[:, names2]
    cla2_mooc_copy = cla2_mooc.copy(deep=True)

    # for index, row in cla2_mooc.iterrows():
    #     for col in cla2_mooc.columns[1:]:
    #         value = row[col][0] if isinstance(row[col], (list, pd.Series)) and len(row[col]) > 0 else row[col]
    #         if pd.isna(value) or value == 0 or value > timestamp2:
    #             cla2_mooc.at[index, col] = 0

    # tasks_completed_1 = (cla2_mooc.iloc[:, 1:13].notna()).sum(axis=1)
    # tasks_completed_2 = (cla2_mooc.iloc[:, 13:16].notna()).sum(axis=1)
    # tasks_completed_3 = (cla2_mooc.iloc[:, 16:19].notna()).sum(axis=1)
    # cla2_mooc['完成video.%'] = tasks_completed_1 / 6
    # cla2_mooc['完成chapter.%'] = tasks_completed_2 / 4
    # cla2_mooc['完成homework.%'] = tasks_completed_3 / 4
    # cla2_mooc['完成all.%'] = (tasks_completed_1 + tasks_completed_2 + tasks_completed_3) / 14

    cla2_mooc = add_completion_columns(cla2_mooc, cutoff_ts=timestamp2, strict_scope=True)
    cla2_mooc = process_dataframe_for_lels(cla2_mooc, timestamp_value=timestamp2)

    v_end, c_end, h_end = ends_from_names(names2) 
    cla2_mooc = Calculate_method.calculate_LE(cla2_mooc, v_end, c_end, h_end, cla2_mooc)
    cla2_mooc = Calculate_method.calculate_LS(cla2_mooc, v_end, c_end, h_end, cla2_mooc)
    cla2_mooc = Calculate_method.calculate_LAcc_RPI(cla2_mooc, v_end, c_end, h_end, cla2_mooc)
    cla2_mooc=attach_offline_and_fixed(cla2_mooc)
    # 保留有标签的行，缺失填 0
    cla2_mooc = cla2_mooc.dropna(subset=['grade_label'])
    cla2_mooc = cla2_mooc.fillna(0)

# 保留所需特征列
    cla2_mooc = keep_only_new_features(cla2_mooc)

# 确定文件保存路径
    cla2_Save_path = os.path.join(Save_path, 'Jieduan2.csv')

# merge 避免覆盖
    cla2_mooc_copy = cla2_mooc_copy.merge(
        cla2_mooc, on="SID", how="left", suffixes=("", "_new")
    )
    cla2_mooc_copy.rename(
        columns={c: c.replace("_new", "") for c in cla2_mooc_copy.columns if c.endswith("_new")},
        inplace=True
    )

    # 写入 CSV
    cla2_mooc_copy = merge_stage_copy(cla2_mooc_copy, cla2_mooc)
    cla2_mooc_copy = add_cumulative_homework_grade(cla2_mooc_copy)
    cla2_mooc_copy.set_index('SID', inplace=True)
    cla2_mooc_copy.to_csv(cla2_Save_path)

    cla3_mooc = cla_mooc.loc[:, names3]
    cla3_mooc_copy = cla3_mooc.copy(deep=True)

    # for index, row in cla3_mooc.iterrows():
    #     for col in cla3_mooc.columns[1:]:
    #         value = row[col][0] if isinstance(row[col], (list, pd.Series)) and len(row[col]) > 0 else row[col]
    #         if pd.isna(value) or value == 0 or value > timestamp3:
    #             cla3_mooc.at[index, col] = 0

    # tasks_completed_1 = (cla3_mooc.iloc[:, 1:3].notna()).sum(axis=1)
    # tasks_completed_2 = (cla3_mooc.iloc[:, 3:4].notna()).sum(axis=1)
    # tasks_completed_3 = (cla3_mooc.iloc[:, 4:5].notna()).sum(axis=1)
    # cla3_mooc['完成video.%'] = tasks_completed_1 / 2
    # cla3_mooc['完成chapter.%'] = tasks_completed_2 / 1
    # cla3_mooc['完成homework.%'] = tasks_completed_3 / 1
    # cla3_mooc['完成all.%'] = (tasks_completed_1 + tasks_completed_2 + tasks_completed_3) / 4

    cla3_mooc = add_completion_columns(cla3_mooc, cutoff_ts=timestamp3, strict_scope=True)
    cla3_mooc = process_dataframe_for_lels(cla3_mooc, timestamp_value=timestamp3)

    v_end, c_end, h_end = ends_from_names(names3)  # 或 names2 / names12 / ...
    cla3_mooc = Calculate_method.calculate_LE(cla3_mooc, v_end, c_end, h_end, cla3_mooc)
    cla3_mooc = Calculate_method.calculate_LS(cla3_mooc, v_end, c_end, h_end, cla3_mooc)
    cla3_mooc = Calculate_method.calculate_LAcc_RPI(cla3_mooc, v_end, c_end, h_end, cla3_mooc)
    cla3_mooc=attach_offline_and_fixed(cla3_mooc)
    # 保留有标签的行，缺失填 0
    cla3_mooc = cla3_mooc.dropna(subset=['grade_label'])
    cla3_mooc = cla3_mooc.fillna(0)

# 保留所需特征列
    cla3_mooc = keep_only_new_features(cla3_mooc)

# 确定文件保存路径
    cla3_Save_path = os.path.join(Save_path, 'Jieduan3.csv')
# merge 避免覆盖
    cla3_mooc_copy = cla3_mooc_copy.merge(
        cla3_mooc, on="SID", how="left", suffixes=("", "_new")
    )
    cla3_mooc_copy.rename(
        columns={c: c.replace("_new", "") for c in cla3_mooc_copy.columns if c.endswith("_new")},
        inplace=True
    )

    # 写入 CSV
    cla3_mooc_copy = merge_stage_copy(cla3_mooc_copy, cla3_mooc)
    cla3_mooc_copy = add_cumulative_homework_grade(cla3_mooc_copy)
    cla3_mooc_copy.set_index('SID', inplace=True)
    cla3_mooc_copy.to_csv(cla3_Save_path)

    cla4_mooc = cla_mooc.loc[:, names4]
    cla4_mooc_copy = cla4_mooc.copy(deep=True)

    # for index, row in cla4_mooc.iterrows():
    #     for col in cla4_mooc.columns[1:]:
    #         value = row[col][0] if isinstance(row[col], (list, pd.Series)) and len(row[col]) > 0 else row[col]
    #         if pd.isna(value) or value == 0 or value > timestamp4:
    #             cla4_mooc.at[index, col] = 0

    # tasks_completed_1 = (cla4_mooc.iloc[:, 1:6].notna()).sum(axis=1)
    # tasks_completed_2 = (cla4_mooc.iloc[:, 6:9].notna()).sum(axis=1)
    # tasks_completed_3 = (cla4_mooc.iloc[:, 11:16].notna()).sum(axis=1)
    # cla4_mooc['完成video.%'] = tasks_completed_1 / 5
    # cla4_mooc['完成chapter.%'] = tasks_completed_2 / 3
    # cla4_mooc['完成homework.%'] = tasks_completed_3 / 5
    # cla4_mooc['完成all.%'] = (tasks_completed_1 + tasks_completed_2 + tasks_completed_3) / 13
    cla4_mooc = add_completion_columns(cla4_mooc, cutoff_ts=timestamp4, strict_scope=True)
    cla4_mooc = process_dataframe_for_lels(cla4_mooc, timestamp_value=timestamp4)

    v_end, c_end, h_end = ends_from_names(names4)  # 或 names2 / names12 / ...
    cla4_mooc = Calculate_method.calculate_LE(cla4_mooc, v_end, c_end, h_end, cla4_mooc)
    cla4_mooc = Calculate_method.calculate_LS(cla4_mooc, v_end, c_end, h_end, cla4_mooc)
    cla4_mooc = Calculate_method.calculate_LAcc_RPI(cla4_mooc, v_end, c_end, h_end, cla4_mooc)
    cla4_mooc=attach_offline_and_fixed(cla4_mooc)
    # 保留有标签的行，缺失填 0
    cla4_mooc = cla4_mooc.dropna(subset=['grade_label'])
    cla4_mooc = cla4_mooc.fillna(0)

# 保留所需特征列
    cla4_mooc = keep_only_new_features(cla4_mooc)

# 确定文件保存路径
    cla4_Save_path = os.path.join(Save_path, 'Jieduan4.csv')

# merge 避免覆盖
    cla4_mooc_copy = cla4_mooc_copy.merge(
        cla4_mooc, on="SID", how="left", suffixes=("", "_new")
    )
    cla4_mooc_copy.rename(
        columns={c: c.replace("_new", "") for c in cla4_mooc_copy.columns if c.endswith("_new")},
        inplace=True
    )

    # 写入 CSV
    cla4_mooc_copy = merge_stage_copy(cla4_mooc_copy, cla4_mooc)
    cla4_mooc_copy = add_cumulative_homework_grade(cla4_mooc_copy)
    cla4_mooc_copy.set_index('SID', inplace=True)
    cla4_mooc_copy.to_csv(cla4_Save_path)

    cla5_mooc = cla_mooc.loc[:, names5]
    cla5_mooc_copy = cla5_mooc.copy(deep=True)

    # for index, row in cla5_mooc.iterrows():
    #     for col in cla5_mooc.columns[1:]:
    #         value = row[col][0] if isinstance(row[col], (list, pd.Series)) and len(row[col]) > 0 else row[col]
    #         if pd.isna(value) or value == 0 or value > timestamp5:
    #             cla5_mooc.at[index, col] = 0

    # tasks_completed_1 = (cla5_mooc.iloc[:, 1:11].notna()).sum(axis=1)
    # tasks_completed_2 = (cla5_mooc.iloc[:, 11:13].notna()).sum(axis=1)
    # tasks_completed_3 = (cla5_mooc.iloc[:, 13:16].notna()).sum(axis=1)
    # cla5_mooc['完成video.%'] = tasks_completed_1 / 10
    # cla5_mooc['完成chapter.%'] = tasks_completed_2 / 2
    # cla5_mooc['完成homework.%'] = tasks_completed_3 / 3
    # cla5_mooc['完成all.%'] = (tasks_completed_1 + tasks_completed_2 + tasks_completed_3) / 15
    cla5_mooc = add_completion_columns(cla5_mooc, cutoff_ts=timestamp5, strict_scope=True)
    cla5_mooc = process_dataframe_for_lels(cla5_mooc, timestamp_value=timestamp5)
    
    v_end, c_end, h_end = ends_from_names(names5)  # 或 names2 / names12 / ...
    cla5_mooc = Calculate_method.calculate_LE(cla5_mooc, v_end, c_end, h_end, cla5_mooc)
    cla5_mooc = Calculate_method.calculate_LS(cla5_mooc, v_end, c_end, h_end, cla5_mooc)
    cla5_mooc = Calculate_method.calculate_LAcc_RPI(cla5_mooc, v_end, c_end, h_end, cla5_mooc)
    cla5_mooc=attach_offline_and_fixed(cla5_mooc)
    # 保留有标签的行，缺失填 0
    cla5_mooc = cla5_mooc.dropna(subset=['grade_label'])
    cla5_mooc = cla5_mooc.fillna(0)
    cla5_mooc = keep_only_new_features(cla5_mooc)
    cla5_mooc = attach_all_offline_times(cla5_mooc, cla_mooc,5)

# merge 避免覆盖
    cla5_mooc_copy = cla5_mooc_copy.merge(
        cla5_mooc, on="SID", how="left", suffixes=("", "_new")
    )
    cla5_mooc_copy.rename(
        columns={c: c.replace("_new", "") for c in cla5_mooc_copy.columns if c.endswith("_new")},
        inplace=True
    )

    cla5_Save_path = os.path.join(Save_path, 'Jieduan5.csv')

    cla5_mooc_copy = merge_stage_copy(cla5_mooc_copy, cla5_mooc)
    cla5_mooc_copy = add_cumulative_homework_grade(cla5_mooc_copy)
    cla5_mooc_copy.set_index('SID', inplace=True)
    if len(exam_cols_1_2_exist) > 1:
        cla5_mooc_copy = pd.merge(cla5_mooc_copy.reset_index(), cla_mooc[exam_cols_1_2_exist], on='SID', how='left').set_index('SID')
    cla5_mooc_copy.to_csv(cla5_Save_path)


    cla6_mooc = cla_mooc.loc[:, names6] 
    cla6_mooc_copy = cla6_mooc.copy(deep=True)

    # for index, row in cla6_mooc.iterrows():
    #     for col in cla6_mooc.columns[1:]:  
    #         value = row[col][0] if isinstance(row[col], (list, pd.Series)) and len(row[col]) > 0 else row[col]
    #         if pd.isna(value) or value == 0 or value > timestamp5:
    #             cla6_mooc.at[index, col] = 0

    # tasks_completed_1 = (cla6_mooc.iloc[:, 1:2].notna()).sum(axis=1)  
    # tasks_completed_2 = (cla6_mooc.iloc[:, 2:3].notna()).sum(axis=1)  
    # tasks_completed_3 = (cla6_mooc.iloc[:, 3:4].notna()).sum(axis=1)  
    # cla6_mooc['完成video.%'] = tasks_completed_1 / 1
    # cla6_mooc['完成chapter.%'] = tasks_completed_2 / 1
    # cla6_mooc['完成homework.%'] = tasks_completed_3 / 1
    # cla6_mooc['完成all.%'] = (tasks_completed_1 + tasks_completed_2 + tasks_completed_3) / 3
    cla6_mooc = add_completion_columns(cla6_mooc, cutoff_ts=timestamp5, strict_scope=True)
    cla6_mooc = process_dataframe_for_lels(cla6_mooc, timestamp_value=timestamp5)
    
    v_end, c_end, h_end = ends_from_names(names6)  
    cla6_mooc = Calculate_method.calculate_LE(cla6_mooc, v_end, c_end, h_end, cla6_mooc)
    cla6_mooc = Calculate_method.calculate_LS(cla6_mooc, v_end, c_end, h_end, cla6_mooc)
    cla6_mooc = Calculate_method.calculate_LAcc_RPI(cla6_mooc, v_end, c_end, h_end, cla6_mooc)
    cla6_mooc=attach_offline_and_fixed(cla6_mooc)
    cla6_mooc = cla6_mooc.dropna(subset=['grade_label'])
    cla6_mooc = cla6_mooc.fillna(0)
    cla6_mooc = keep_only_new_features(cla6_mooc)
    cla6_mooc = attach_all_offline_times(cla6_mooc, cla_mooc,6)

# merge 避免覆盖
    cla6_mooc_copy = cla6_mooc_copy.merge(
        cla6_mooc, on="SID", how="left", suffixes=("", "_new")
    )
    cla6_mooc_copy.rename(
        columns={c: c.replace("_new", "") for c in cla6_mooc_copy.columns if c.endswith("_new")},
        inplace=True
    )
    
    cla6_Save_path = os.path.join(Save_path, 'Jieduan6.csv')
    cla6_mooc_copy = merge_stage_copy(cla6_mooc_copy, cla6_mooc)
    cla6_mooc_copy = add_cumulative_homework_grade(cla6_mooc_copy)
    cla6_mooc_copy.set_index('SID', inplace=True)
    if len(exam_cols_all_exist) > 1:
        cla6_mooc_copy = pd.merge(cla6_mooc_copy.reset_index(), cla_mooc[exam_cols_all_exist], on='SID', how='left').set_index('SID')
    cla6_mooc_copy.to_csv(cla6_Save_path)


    cla12_mooc = cla_mooc.loc[:, names12] 
    cla12_mooc_copy = cla12_mooc.copy(deep=True)
    # for index, row in cla12_mooc.iterrows():
    #     for col in cla12_mooc.columns[1:]:  
    #         value = row[col][0] if isinstance(row[col], (list, pd.Series)) and len(row[col]) > 0 else row[col]
    #         if pd.isna(value) or value == 0 or value > timestamp2:
    #             cla12_mooc.at[index, col] = 0
    # tasks_completed_1 = (cla12_mooc.iloc[:, 1:23].notna()).sum(axis=1)
    # tasks_completed_2 = (cla12_mooc.iloc[:, 23:40].notna()).sum(axis=1) 
    # tasks_completed_3 = (cla12_mooc.iloc[:, 40:44].notna()).sum(axis=1)
    # cla12_mooc['完成video.%'] = tasks_completed_1 / 22
    # cla12_mooc['完成chapter.%'] = tasks_completed_2 / 7
    # cla12_mooc['完成homework.%'] = tasks_completed_3 / 4
    # cla12_mooc['完成all.%'] = (tasks_completed_1 + tasks_completed_2 + tasks_completed_3) / 33
    cla12_mooc = add_completion_columns(cla12_mooc, cutoff_ts=timestamp2, strict_scope=True)
    cla12_mooc = process_dataframe_for_lels(cla12_mooc, timestamp_value=timestamp2)
    v_end, c_end, h_end = ends_from_names(names12)  
    cla12_mooc = Calculate_method.calculate_LE(cla12_mooc, v_end, c_end, h_end, cla12_mooc)
    cla12_mooc = Calculate_method.calculate_LS(cla12_mooc, v_end, c_end, h_end, cla12_mooc)
    cla12_mooc = Calculate_method.calculate_LAcc_RPI(cla12_mooc, v_end, c_end, h_end, cla12_mooc)
    cla12_mooc=attach_offline_and_fixed(cla12_mooc)
    # 保留有标签的行，缺失填 0
    cla12_mooc = cla12_mooc.dropna(subset=['grade_label'])
    cla12_mooc = cla12_mooc.fillna(0)
    cla12_mooc = keep_only_new_features(cla12_mooc)

# 确定文件保存路径
    cla12_Save_path = os.path.join(Save_path, 'Jieduan12.csv')

# merge 避免覆盖
    cla12_mooc_copy = cla12_mooc_copy.merge(
        cla12_mooc, on="SID", how="left", suffixes=("", "_new")
    )
    cla12_mooc_copy.rename(
        columns={c: c.replace("_new", "") for c in cla12_mooc_copy.columns if c.endswith("_new")},
        inplace=True
    )
    cla12_mooc_copy = merge_stage_copy(cla12_mooc_copy, cla12_mooc)
    cla12_mooc_copy = add_cumulative_homework_grade(cla12_mooc_copy)
    cla12_mooc_copy.set_index('SID', inplace=True)
    cla12_mooc_copy.to_csv(cla12_Save_path)

    cla23_mooc = cla_mooc.loc[:, names23]  
    cla23_mooc_copy = cla23_mooc.copy(deep=True)
    # for index, row in cla23_mooc.iterrows():
    #     for col in cla23_mooc.columns[1:]: 
    #         value = row[col][0] if isinstance(row[col], (list, pd.Series)) and len(row[col]) > 0 else row[col]
    #         if pd.isna(value) or value == 0 or value > timestamp3:
    #             cla23_mooc.at[index, col] = 0
    # tasks_completed_1 = (cla23_mooc.iloc[:, 1:15].notna()).sum(axis=1) 
    # tasks_completed_2 = (cla23_mooc.iloc[:, 15:19].notna()).sum(axis=1)
    # tasks_completed_3 = (cla23_mooc.iloc[:, 19:22].notna()).sum(axis=1)
    # cla23_mooc['完成video.%'] = tasks_completed_1 / 14
    # cla23_mooc['完成chapter.%'] = tasks_completed_2 / 4
    # cla23_mooc['完成homework.%'] = tasks_completed_3 / 3
    # cla23_mooc['完成all.%'] = (tasks_completed_1 + tasks_completed_2 + tasks_completed_3) / 21
    cla23_mooc = add_completion_columns(cla23_mooc, cutoff_ts=timestamp3, strict_scope=True)
    cla23_mooc = process_dataframe_for_lels(cla23_mooc, timestamp_value=timestamp3)
    v_end, c_end, h_end = ends_from_names(names23)  
    cla23_mooc = Calculate_method.calculate_LE(cla23_mooc, v_end, c_end, h_end, cla23_mooc)
    cla23_mooc = Calculate_method.calculate_LS(cla23_mooc, v_end, c_end, h_end, cla23_mooc)
    cla23_mooc = Calculate_method.calculate_LAcc_RPI(cla23_mooc, v_end, c_end, h_end, cla23_mooc)
    cla23_mooc=attach_offline_and_fixed(cla23_mooc)
    cla23_mooc = cla23_mooc.dropna(subset=['grade_label'])
    cla23_mooc = cla23_mooc.fillna(0)
    cla23_mooc = keep_only_new_features(cla23_mooc)

# 确定文件保存路径
    cla23_Save_path = os.path.join(Save_path, 'Jieduan23.csv')

# merge 避免覆盖
    cla23_mooc_copy = cla23_mooc_copy.merge(
        cla23_mooc, on="SID", how="left", suffixes=("", "_new")
    )
    cla23_mooc_copy.rename(
        columns={c: c.replace("_new", "") for c in cla23_mooc_copy.columns if c.endswith("_new")},
        inplace=True
    )
    cla23_mooc_copy = merge_stage_copy(cla23_mooc_copy, cla23_mooc)
    cla23_mooc_copy = add_cumulative_homework_grade(cla23_mooc_copy)
    cla23_mooc_copy.set_index('SID', inplace=True)
    cla23_mooc_copy.to_csv(cla23_Save_path)

    cla34_mooc = cla_mooc.loc[:, names34] 
    cla34_mooc_copy = cla34_mooc.copy(deep=True)
    # for index, row in cla34_mooc.iterrows():
    #     for col in cla34_mooc.columns[1:]:  
    #         value = row[col][0] if isinstance(row[col], (list, pd.Series)) and len(row[col]) > 0 else row[col]
    #         if pd.isna(value) or value == 0 or value > timestamp4:
    #             cla34_mooc.at[index, col] = 0
    # tasks_completed_1 = (cla34_mooc.iloc[:, 1:8].notna()).sum(axis=1) 
    # tasks_completed_2 = (cla34_mooc.iloc[:, 8:12].notna()).sum(axis=1) 
    # tasks_completed_3 = (cla34_mooc.iloc[:, 12:17].notna()).sum(axis=1)
    # cla34_mooc['完成video.%'] = tasks_completed_1 / 7
    # cla34_mooc['完成chapter.%'] = tasks_completed_2 / 4
    # cla34_mooc['完成homework.%'] = tasks_completed_3 / 5
    # cla34_mooc['完成all.%'] = (tasks_completed_1 + tasks_completed_2 + tasks_completed_3) / 16
    cla34_mooc = add_completion_columns(cla34_mooc, cutoff_ts=timestamp4, strict_scope=True)
    cla34_mooc = process_dataframe_for_lels(cla34_mooc, timestamp_value=timestamp4)
    v_end, c_end, h_end = ends_from_names(names34)  
    cla34_mooc = Calculate_method.calculate_LE(cla34_mooc, v_end, c_end, h_end, cla34_mooc)
    cla34_mooc = Calculate_method.calculate_LS(cla34_mooc, v_end, c_end, h_end, cla34_mooc)
    cla34_mooc = Calculate_method.calculate_LAcc_RPI(cla34_mooc, v_end, c_end, h_end, cla34_mooc)
    cla34_mooc=attach_offline_and_fixed(cla34_mooc)
    cla34_mooc = cla34_mooc.dropna(subset=['grade_label'])
    cla34_mooc = cla34_mooc.fillna(0)
    cla34_mooc = keep_only_new_features(cla34_mooc)

# 确定文件保存路径
    cla34_Save_path = os.path.join(Save_path, 'Jieduan34.csv')

# merge 避免覆盖
    cla34_mooc_copy = cla34_mooc_copy.merge(
        cla34_mooc, on="SID", how="left", suffixes=("", "_new")
    )
    cla34_mooc_copy.rename(
        columns={c: c.replace("_new", "") for c in cla34_mooc_copy.columns if c.endswith("_new")},
        inplace=True
    )
    cla34_mooc_copy = merge_stage_copy(cla34_mooc_copy, cla34_mooc)
    cla34_mooc_copy = add_cumulative_homework_grade(cla34_mooc_copy)
    cla34_mooc_copy.set_index('SID', inplace=True)
    cla34_mooc_copy.to_csv(cla34_Save_path)

    cla45_mooc = cla_mooc.loc[:, names45]  
    cla45_mooc_copy = cla45_mooc.copy(deep=True)
    # for index, row in cla45_mooc.iterrows():
    #     for col in cla45_mooc.columns[1:]:  
    #         value = row[col][0] if isinstance(row[col], (list, pd.Series)) and len(row[col]) > 0 else row[col]
    #         if pd.isna(value) or value == 0 or value > timestamp5:
    #             cla45_mooc.at[index, col] = 0
    # tasks_completed_1 = (cla45_mooc.iloc[:, 1:15].notna()).sum(axis=1) 
    # tasks_completed_2 = (cla45_mooc.iloc[:, 15:20].notna()).sum(axis=1)  
    # tasks_completed_3 = (cla45_mooc.iloc[:, 20:27].notna()).sum(axis=1) 
    # cla45_mooc['完成video.%'] = tasks_completed_1 / 14
    # cla45_mooc['完成chapter.%'] = tasks_completed_2 / 5
    # cla45_mooc['完成homework.%'] = tasks_completed_3 / 7
    # cla45_mooc['完成all.%'] = (tasks_completed_1 + tasks_completed_2 + tasks_completed_3) / 26
    cla45_mooc = add_completion_columns(cla45_mooc, cutoff_ts=timestamp5, strict_scope=True)
    cla45_mooc = process_dataframe_for_lels(cla45_mooc, timestamp_value=timestamp5)
    v_end, c_end, h_end = ends_from_names(names45)  
    cla45_mooc = Calculate_method.calculate_LE(cla45_mooc, v_end, c_end, h_end, cla45_mooc)
    cla45_mooc = Calculate_method.calculate_LS(cla45_mooc, v_end, c_end, h_end, cla45_mooc)
    cla45_mooc = Calculate_method.calculate_LAcc_RPI(cla45_mooc, v_end, c_end, h_end, cla45_mooc)
    cla45_mooc=attach_offline_and_fixed(cla45_mooc)
    cla45_mooc = cla45_mooc.dropna(subset=['grade_label'])
    cla45_mooc = cla45_mooc.fillna(0)
    cla45_mooc = keep_only_new_features(cla45_mooc)
    cla45_mooc = attach_all_offline_times(cla45_mooc, cla_mooc,5)

# 确定文件保存路径
    cla45_Save_path = os.path.join(Save_path, 'Jieduan45.csv')

# merge 避免覆盖
    cla45_mooc_copy = cla45_mooc_copy.merge(
        cla45_mooc, on="SID", how="left", suffixes=("", "_new")
    )
    cla45_mooc_copy.rename(
        columns={c: c.replace("_new", "") for c in cla45_mooc_copy.columns if c.endswith("_new")},
        inplace=True
    )
    cla45_mooc_copy = merge_stage_copy(cla45_mooc_copy, cla45_mooc)
    cla45_mooc_copy = add_cumulative_homework_grade(cla45_mooc_copy)
    cla45_mooc_copy.set_index('SID', inplace=True)
    if len(exam_cols_1_2_exist) > 1:
        cla45_mooc_copy = pd.merge(cla45_mooc_copy.reset_index(), cla_mooc[exam_cols_1_2_exist], on='SID', how='left').set_index('SID')
    cla45_mooc_copy.to_csv(cla45_Save_path)

    cla56_mooc = cla_mooc.loc[:, names56]  
    cla56_mooc_copy = cla56_mooc.copy(deep=True)
    # for index, row in cla56_mooc.iterrows():
    #     for col in cla56_mooc.columns[1:]: 
    #         value = row[col][0] if isinstance(row[col], (list, pd.Series)) and len(row[col]) > 0 else row[col]
    #         if pd.isna(value) or value == 0 or value > cla56_mooc[col].max():
    #             cla56_mooc.at[index, col] = 0
    # tasks_completed_1 = (cla56_mooc.iloc[:, 1:11].notna()).sum(axis=1) 
    # tasks_completed_2 = (cla56_mooc.iloc[:, 11:13].notna()).sum(axis=1)  
    # tasks_completed_3 = (cla56_mooc.iloc[:, 13:16].notna()).sum(axis=1) 
    # cla56_mooc['完成video.%'] = tasks_completed_1 / 10
    # cla56_mooc['完成chapter.%'] = tasks_completed_2 / 2
    # cla56_mooc['完成homework.%'] = tasks_completed_3 / 3
    # cla56_mooc['完成all.%'] = (tasks_completed_1 + tasks_completed_2 + tasks_completed_3) / 15
    cla56_mooc = add_completion_columns(cla56_mooc, cutoff_ts=timestamp5, strict_scope=True)
    cla56_mooc = process_dataframe_for_lels(cla56_mooc, timestamp_value=timestamp5)
    v_end, c_end, h_end = ends_from_names(names56)  
    cla56_mooc = Calculate_method.calculate_LE(cla56_mooc, v_end, c_end, h_end, cla56_mooc)
    cla56_mooc = Calculate_method.calculate_LS(cla56_mooc, v_end, c_end, h_end, cla56_mooc)
    cla56_mooc = Calculate_method.calculate_LAcc_RPI(cla56_mooc, v_end, c_end, h_end, cla56_mooc)
    cla56_mooc=attach_offline_and_fixed(cla56_mooc)
    cla56_mooc = cla56_mooc.dropna(subset=['grade_label'])
    cla56_mooc = cla56_mooc.fillna(0)
    cla56_mooc = keep_only_new_features(cla56_mooc)
    cla56_mooc = attach_all_offline_times(cla56_mooc, cla_mooc,56)

# 确定文件保存路径
    cla56_Save_path = os.path.join(Save_path, 'Jieduan56.csv')

# merge 避免覆盖
    cla56_mooc_copy = cla56_mooc_copy.merge(
        cla56_mooc, on="SID", how="left", suffixes=("", "_new")
    )
    cla56_mooc_copy.rename(
        columns={c: c.replace("_new", "") for c in cla56_mooc_copy.columns if c.endswith("_new")},
        inplace=True
    )
    cla56_mooc_copy = merge_stage_copy(cla56_mooc_copy, cla56_mooc)
    cla56_mooc_copy = add_cumulative_homework_grade(cla56_mooc_copy)
    cla56_mooc_copy.set_index('SID', inplace=True)
    if len(exam_cols_all_exist) > 1:
        cla56_mooc_copy = pd.merge(cla56_mooc_copy.reset_index(), cla_mooc[exam_cols_all_exist], on='SID', how='left').set_index('SID')
    cla56_mooc_copy.to_csv(cla56_Save_path)

    cla123_mooc = cla_mooc.loc[:, names123]
    cla123_mooc_copy = cla123_mooc.copy(deep=True)
    # for index, row in cla123_mooc.iterrows():
    #     for col in cla123_mooc.columns[1:]:  
    #         value = row[col][0] if isinstance(row[col], (list, pd.Series)) and len(row[col]) > 0 else row[col]
    #         if pd.isna(value) or value == 0 or value > timestamp3:
    #             cla123_mooc.at[index, col] = 0
    # tasks_completed_1 = (cla123_mooc.iloc[:, 1:25].notna()).sum(axis=1) 
    # tasks_completed_2 = (cla123_mooc.iloc[:, 25:33].notna()).sum(axis=1)
    # tasks_completed_3 = (cla123_mooc.iloc[:, 33:37].notna()).sum(axis=1)
    # cla123_mooc['完成video.%'] = tasks_completed_1 / 24
    # cla123_mooc['完成chapter.%'] = tasks_completed_2 / 8
    # cla123_mooc['完成homework.%'] = tasks_completed_3 / 4
    # cla123_mooc['完成all.%'] = (tasks_completed_1 + tasks_completed_2 + tasks_completed_3) / 36
    cla123_mooc = add_completion_columns(cla123_mooc, cutoff_ts=timestamp3, strict_scope=True)
    cla123_mooc = process_dataframe_for_lels(cla123_mooc, timestamp_value=timestamp3)
    v_end, c_end, h_end = ends_from_names(names123)  
    cla123_mooc = Calculate_method.calculate_LE(cla123_mooc, v_end, c_end, h_end, cla123_mooc)
    cla123_mooc = Calculate_method.calculate_LS(cla123_mooc, v_end, c_end, h_end, cla123_mooc)
    cla123_mooc = Calculate_method.calculate_LAcc_RPI(cla123_mooc, v_end, c_end, h_end, cla123_mooc)
    cla123_mooc=attach_offline_and_fixed(cla123_mooc)
    cla123_mooc = cla123_mooc.dropna(subset=['grade_label'])
    cla123_mooc = cla123_mooc.fillna(0)
    cla123_mooc = keep_only_new_features(cla123_mooc)

# 确定文件保存路径
    cla123_Save_path = os.path.join(Save_path, 'Jieduan123.csv')

# merge 避免覆盖
    cla123_mooc_copy = cla123_mooc_copy.merge(
        cla123_mooc, on="SID", how="left", suffixes=("", "_new")
    )
    cla123_mooc_copy.rename(
        columns={c: c.replace("_new", "") for c in cla123_mooc_copy.columns if c.endswith("_new")},
        inplace=True
    )
    cla123_mooc_copy = merge_stage_copy(cla123_mooc_copy, cla123_mooc)
    cla123_mooc_copy = add_cumulative_homework_grade(cla123_mooc_copy)
    cla123_mooc_copy.set_index('SID', inplace=True)
    cla123_mooc_copy.to_csv(cla123_Save_path)


    cla1234_mooc = cla_mooc.loc[:, names1234]  
    cla1234_mooc_copy = cla1234_mooc.copy(deep=True)
    # for index, row in cla1234_mooc.iterrows():
    #     for col in cla1234_mooc.columns[1:]:  
    #         value = row[col][0] if isinstance(row[col], (list, pd.Series)) and len(row[col]) > 0 else row[col]
    #         if pd.isna(value) or value == 0 or value > timestamp4:
    #             cla1234_mooc.at[index, col] = 0
    # tasks_completed_1 = (cla1234_mooc.iloc[:, 1:29].notna()).sum(axis=1) 
    # tasks_completed_2 = (cla1234_mooc.iloc[:, 29:40].notna()).sum(axis=1)
    # tasks_completed_3 = (cla1234_mooc.iloc[:, 40:48].notna()).sum(axis=1)
    # cla1234_mooc['完成video.%'] = tasks_completed_1 / 28
    # cla1234_mooc['完成chapter.%'] = tasks_completed_2 / 11
    # cla1234_mooc['完成homework.%'] = tasks_completed_3 / 8
    # cla1234_mooc['完成all.%'] = (tasks_completed_1 + tasks_completed_2 + tasks_completed_3) / 47
    cla1234_mooc = add_completion_columns(cla1234_mooc, cutoff_ts=timestamp4, strict_scope=True)
    cla1234_mooc = process_dataframe_for_lels(cla1234_mooc, timestamp_value=timestamp4)
    v_end, c_end, h_end = ends_from_names(names1234)  
    cla1234_mooc = Calculate_method.calculate_LE(cla1234_mooc, v_end, c_end, h_end, cla1234_mooc)
    cla1234_mooc = Calculate_method.calculate_LS(cla1234_mooc, v_end, c_end, h_end, cla1234_mooc)
    cla1234_mooc = Calculate_method.calculate_LAcc_RPI(cla1234_mooc, v_end, c_end, h_end, cla1234_mooc)
    cla1234_mooc=attach_offline_and_fixed(cla1234_mooc)
    cla1234_mooc = cla1234_mooc.dropna(subset=['grade_label'])
    cla1234_mooc = cla1234_mooc.fillna(0)
    cla1234_mooc = keep_only_new_features(cla1234_mooc)

# 确定文件保存路径
    cla1234_Save_path = os.path.join(Save_path, 'Jieduan1234.csv')

# merge 避免覆盖
    cla1234_mooc_copy = cla1234_mooc_copy.merge(
        cla1234_mooc, on="SID", how="left", suffixes=("", "_new")
    )
    cla1234_mooc_copy.rename(
        columns={c: c.replace("_new", "") for c in cla1234_mooc_copy.columns if c.endswith("_new")},
        inplace=True
    )
    cla1234_mooc_copy = merge_stage_copy(cla1234_mooc_copy, cla1234_mooc)
    cla1234_mooc_copy = add_cumulative_homework_grade(cla1234_mooc_copy)
    cla1234_mooc_copy.set_index('SID', inplace=True)
    cla1234_mooc_copy.to_csv(cla1234_Save_path)

    cla12345_mooc = cla_mooc.loc[:, names12345]  
    cla12345_mooc_copy = cla12345_mooc.copy(deep=True)
    # for index, row in cla12345_mooc.iterrows():
    #     for col in cla12345_mooc.columns[1:]:  
    #         value = row[col][0] if isinstance(row[col], (list, pd.Series)) and len(row[col]) > 0 else row[col]
    #         if pd.isna(value) or value == 0 or value > timestamp5:
    #             cla12345_mooc.at[index, col] = 0
    # tasks_completed_1 = (cla12345_mooc.iloc[:, 1:38].notna()).sum(axis=1) 
    # tasks_completed_2 = (cla12345_mooc.iloc[:, 38:51].notna()).sum(axis=1)
    # tasks_completed_3 = (cla12345_mooc.iloc[:, 51:61].notna()).sum(axis=1)
    # cla12345_mooc['完成video.%'] = tasks_completed_1 / 37
    # cla12345_mooc['完成chapter.%'] = tasks_completed_2 / 13
    # cla12345_mooc['完成homework.%'] = tasks_completed_3 / 10
    # cla12345_mooc['完成all.%'] = (tasks_completed_1 + tasks_completed_2 + tasks_completed_3) / 60
    cla12345_mooc = add_completion_columns(cla12345_mooc, cutoff_ts=timestamp5, strict_scope=True)
    cla12345_mooc = process_dataframe_for_lels(cla12345_mooc, timestamp_value=timestamp5)
    v_end, c_end, h_end = ends_from_names(names12345)  
    cla12345_mooc = Calculate_method.calculate_LE(cla12345_mooc, v_end, c_end, h_end, cla12345_mooc)
    cla12345_mooc = Calculate_method.calculate_LS(cla12345_mooc, v_end, c_end, h_end, cla12345_mooc)
    cla12345_mooc = Calculate_method.calculate_LAcc_RPI(cla12345_mooc, v_end, c_end, h_end, cla12345_mooc)
    cla12345_mooc=attach_offline_and_fixed(cla12345_mooc)
    cla12345_mooc = cla12345_mooc.dropna(subset=['grade_label'])
    cla12345_mooc = cla12345_mooc.fillna(0)
    cla12345_mooc = keep_only_new_features(cla12345_mooc)
    cla12345_mooc = attach_all_offline_times(cla12345_mooc, cla_mooc,5)

# 确定文件保存路径
    cla12345_Save_path = os.path.join(Save_path, 'Jieduan12345.csv')

# merge 避免覆盖
    cla12345_mooc_copy = cla12345_mooc_copy.merge(
        cla12345_mooc, on="SID", how="left", suffixes=("", "_new")
    )
    cla12345_mooc_copy.rename(
        columns={c: c.replace("_new", "") for c in cla12345_mooc_copy.columns if c.endswith("_new")},
        inplace=True
    )
    cla12345_mooc_copy = merge_stage_copy(cla12345_mooc_copy, cla12345_mooc)
    cla12345_mooc_copy = add_cumulative_homework_grade(cla12345_mooc_copy)
    cla12345_mooc_copy.set_index('SID', inplace=True)
    if len(exam_cols_1_2_exist) > 1:
        cla12345_mooc_copy = pd.merge(cla12345_mooc_copy.reset_index(), cla_mooc[exam_cols_1_2_exist], on='SID', how='left').set_index('SID')
    cla12345_mooc_copy.to_csv(cla12345_Save_path)

    cla123456_mooc = cla_mooc.loc[:, names123456]  
    cla123456_mooc_copy = cla123456_mooc.copy(deep=True)
    # for index, row in cla123456_mooc.iterrows():
    #     for col in cla123456_mooc.columns[1:]: 
    #         value = row[col][0] if isinstance(row[col], (list, pd.Series)) and len(row[col]) > 0 else row[col]
    #         if pd.isna(value) or value == 0 or value > timestamp5:
    #             cla123456_mooc.at[index, col] = 0
    # tasks_completed_1 = (cla123456_mooc.iloc[:, 1:38].notna()).sum(axis=1) 
    # tasks_completed_2 = (cla123456_mooc.iloc[:, 38:51].notna()).sum(axis=1)
    # tasks_completed_3 = (cla123456_mooc.iloc[:, 51:61].notna()).sum(axis=1)
    # cla123456_mooc['完成video.%'] = tasks_completed_1 / 37
    # cla123456_mooc['完成chapter.%'] = tasks_completed_2 / 13
    # cla123456_mooc['完成homework.%'] = tasks_completed_3 / 10
    # cla123456_mooc['完成all.%'] = (tasks_completed_1 + tasks_completed_2 + tasks_completed_3) / 60
    cla123456_mooc = add_completion_columns(cla123456_mooc, cutoff_ts=timestamp5, strict_scope=True)
    cla123456_mooc = process_dataframe_for_lels(cla123456_mooc, timestamp_value=timestamp5)
    v_end, c_end, h_end = ends_from_names(names123456)  
    cla123456_mooc = Calculate_method.calculate_LE(cla123456_mooc, v_end, c_end, h_end, cla123456_mooc)
    cla123456_mooc = Calculate_method.calculate_LS(cla123456_mooc, v_end, c_end, h_end, cla123456_mooc)
    cla123456_mooc = Calculate_method.calculate_LAcc_RPI(cla123456_mooc, v_end, c_end, h_end, cla123456_mooc)
    cla123456_mooc=attach_offline_and_fixed(cla123456_mooc)
    cla123456_mooc = cla123456_mooc.dropna(subset=['grade_label'])
    cla123456_mooc = cla123456_mooc.fillna(0)
    cla123456_mooc = keep_only_new_features(cla123456_mooc)
    cla123456_mooc = attach_all_offline_times(cla123456_mooc, cla_mooc,56)

# 确定文件保存路径
    cla123456_Save_path = os.path.join(Save_path, 'Jieduan123456.csv')

# merge 避免覆盖
    cla123456_mooc_copy = cla123456_mooc_copy.merge(
        cla123456_mooc, on="SID", how="left", suffixes=("", "_new")
    )
    cla123456_mooc_copy.rename(
        columns={c: c.replace("_new", "") for c in cla123456_mooc_copy.columns if c.endswith("_new")},
        inplace=True
    )
    cla123456_mooc_copy = merge_stage_copy(cla123456_mooc_copy, cla123456_mooc)
    cla123456_mooc_copy = add_cumulative_homework_grade(cla123456_mooc_copy)
    cla123456_mooc_copy.set_index('SID', inplace=True)
    if len(exam_cols_all_exist) > 1:
        cla123456_mooc_copy = pd.merge(cla123456_mooc_copy.reset_index(), cla_mooc[exam_cols_all_exist], on='SID', how='left').set_index('SID')
    cla123456_mooc_copy.to_csv(cla123456_Save_path)

def Privacy_Protection_Preconduction_MOOC_22_23(folder_path):
    folder_path += 'MOOC/'
    xlsx_files = glob.glob(os.path.join(folder_path, '*.xlsx'))
    for file_path in xlsx_files:
        sheets = ['综合成绩', '综合成绩（各权重项百分制得分）', '学生学习进度详情', '章节学习次数', '任务点完成详情',
                  '音视频观看详情', '讨论参与详情', '作业统计', '考试统计', '章节测验统计', '线下成绩统计']
        processed_sheets = {}
        for sheet in sheets:
            df = pd.read_excel(file_path, sheet_name=sheet, header=2)
            if '学生姓名' in df.columns and '学号/工号' in df.columns:
                df['学号/工号'] = df['学号/工号'].where(df['学号/工号'].notna(), None).astype(str).str.replace(r'\.\d+', '', regex=True)
                df['SID'] = df['学生姓名'].astype(str) + df['学号/工号'].astype(str)
                df['SID'] = df['SID'].apply(hash_data)
                df.drop(columns=['学生姓名', '学号/工号'], inplace=True)
                df.insert(0, 'SID', df.pop('SID'))

            processed_sheets[sheet] = df

        output_file = file_path 
        with pd.ExcelWriter(output_file) as writer:
            for sheet, df in processed_sheets.items():
                df.to_excel(writer, sheet_name=sheet, index=False)

        print(f"the Excel file has been processed: {output_file}")


def Privacy_Protection_Preconduction_offline_22_23(folder_path):
    folder_path += 'offline/'
    xlsx_files = glob.glob(os.path.join(folder_path, '*.xlsx'))
    for file_path in xlsx_files:
        sheets = ['第1次周考', '第2次周考', '第3次周考', '期末考试']
        processed_sheets = {}
        for sheet in sheets:
            df = pd.read_excel(file_path, sheet_name=sheet)
            if '姓名' in df.columns and '登录名' in df.columns:
                df['登录名'] = df['登录名'].where(df['登录名'].notna(), None).astype(str).str.replace(r'\.\d+', '', regex=True)
                df['SID'] = df['姓名'].astype(str) + df['登录名'].astype(str)
                df['SID'] = df['SID'].apply(hash_data)
                df.drop(columns=['姓名', '登录名'], inplace=True)
                df.insert(0, 'SID', df.pop('SID'))
            if '答题总用时' in df.columns:
                df['答题总用时'] = df['答题总用时'].apply(convert_time_to_seconds)
            processed_sheets[sheet] = df

        output_file = file_path 
        with pd.ExcelWriter(output_file) as writer:
            for sheet, df in processed_sheets.items():
                df.to_excel(writer, sheet_name=sheet, index=False)

        print(f"the Excel file has been processed: {output_file}")


def Privacy_Protection_Preconduction_finalgrade_22_23(folder_path):
    folder_path += 'finalgrade/'
    xlsx_files = glob.glob(os.path.join(folder_path, '*.xlsx'))
    for file_path in xlsx_files:
        df = pd.read_excel(file_path)
        if '姓名' in df.columns and '学号' in df.columns:
            df['学号'] = df['学号'].where(df['学号'].notna(), None).astype(str).str.replace(r'\.\d+', '', regex=True)
            df['SID'] = df['姓名'].astype(str) + df['学号'].astype(str)
            df['SID'] = df['SID'].apply(hash_data)
            df.drop(columns=['姓名', '学号'], inplace=True)
            df.insert(0, 'SID', df.pop('SID'))
        if '总成绩' in df.columns:
            df = df[~df['总成绩'].isin(['旷考', '缓考']) & (df['总成绩'] != 0)]
        df.to_excel(file_path, index=False)

        print(f"the Excel file has been processed:{file_path}")

def export_all_jieduan_csv(cla, folder_path):
    os.makedirs(folder_path, exist_ok=True)

    jieduan_map = {
        'Jieduan1.csv': names1,
        'Jieduan2.csv': names2,
        'Jieduan3.csv': names3,
        'Jieduan12.csv': names12,
        'Jieduan23.csv': names23,
        'Jieduan123.csv': names123,
        'Jieduan4.csv': names4,
        'Jieduan5.csv': names5,
        'Jieduan6.csv': names6,
        'Jieduan34.csv': names34,
        'Jieduan45.csv': names45,
        'Jieduan56.csv': names56,
        'Jieduan1234.csv': names1234,
        'Jieduan12345.csv': names12345,
        'Jieduan123456.csv': names123456,
    }

    for filename, cols in jieduan_map.items():
        df = cla[cols].copy()
        df.set_index('SID', inplace=True)
        save_file = os.path.join(folder_path, filename)
        df.to_csv(save_file)
        print(f"finish export{save_file}")


