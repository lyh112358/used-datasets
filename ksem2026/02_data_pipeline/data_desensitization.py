import os
import glob
import pandas as pd
import numpy as np
# ================= 修改处 =================
# 修改为直接导入，因为文件在同一目录下
import Normal_data_conducted_real as ndc  
# =========================================

# ================= 配置区域 =================
# 1. 设置输入数据文件夹路径 (原文件所在位置)
HERE = os.path.dirname(os.path.abspath(__file__))
RAW_ROOT = os.path.join(HERE, '..', '01_data', 'raw_exports')
TARGET_FOLDER = os.path.join(RAW_ROOT, '2025') 

# 2. [新增] 设置输出文件夹路径 (自定义的新文件夹，处理后的文件放这里)
# 如果文件夹不存在，脚本会自动创建
OUTPUT_FOLDER = os.path.join(RAW_ROOT, '2025_deidentified') 

# 3. 设置触发脱敏的特定关键词 (只有文件名包含此词才会处理)
TARGET_KEYWORD = 'THEORY_ONLINE'   # placeholder for the LMS course tag 

# 4. 定义需要被移除的敏感信息列名列表
PII_COLUMNS_TO_DROP = [
    '学生姓名', '姓名', 
    '学号/工号', '学号', 
    '学校', 
    '院系', 
    '专业', 
    '班级',
    'UID'
]
# ===========================================

def clean_id_str(val):
    """
    辅助函数：清理学号/工号
    将浮点数或数字转为纯字符串，去除末尾的 .0
    """
    if pd.isna(val):
        return 'nan'
    s = str(val)
    if s.endswith('.0'):
        return s[:-2]
    return s

def process_single_excel(file_path, output_dir):
    """
    读取Excel，处理所有Sheet，生成脱敏副本并保存到指定输出目录
    """
    file_dir, file_name = os.path.split(file_path)
    base_name, ext = os.path.splitext(file_name)
    
    # 构造副本文件名：原文件名 + dd
    new_file_name = f"{base_name}dd{ext}"
    
    # 修改：保存路径组合使用 output_dir (输出目录) 而不是 file_dir (原目录)
    save_path = os.path.join(output_dir, new_file_name)

    print(f"正在处理: {file_name}")
    print(f"  -> 目标路径: {save_path}")

    try:
        # 读取Excel的所有sheet (sheet_name=None 返回字典)
        # 根据截图，表头在第3行（Index=2），所以设置 header=2
        xls_dict = pd.read_excel(file_path, sheet_name=None, header=2)
        
        # 准备一个写入器
        with pd.ExcelWriter(save_path, engine='openpyxl') as writer:
            
            for sheet_name, df in xls_dict.items():
                print(f"  - 处理 Sheet: {sheet_name}")
                
                # 检查是否包含关键列（姓名和学号），如果有则进行脱敏
                # 兼容 "学生姓名"/"姓名" 和 "学号/工号"/"学号"
                name_col = next((col for col in df.columns if col in ['学生姓名', '姓名']), None)
                id_col = next((col for col in df.columns if col in ['学号/工号', '学号']), None)

                if name_col and id_col:
                    # 1. 构造用于Hash的字符串：姓名 + 学号 (去除.0)
                    combined_str = df[name_col].astype(str) + df[id_col].apply(clean_id_str)
                    
                    # 2. 调用 Normal_data_conducted 中的 hash_data 函数
                    df['SID'] = combined_str.apply(ndc.hash_data)
                    
                    # 3. 将 SID 移动到第一列
                    cols = list(df.columns)
                    if 'SID' in cols:
                        cols.insert(0, cols.pop(cols.index('SID')))
                        df = df[cols]
                    
                    # 4. 删除敏感列
                    current_drop_cols = [c for c in df.columns if c in PII_COLUMNS_TO_DROP]
                    df.drop(columns=current_drop_cols, inplace=True)
                else:
                    print(f"    警告: Sheet '{sheet_name}' 未找到姓名或学号列，跳过脱敏步骤，仅保留原数据。")

                # 将处理后的 DataFrame 写入新文件的对应 Sheet
                df.to_excel(writer, sheet_name=sheet_name, index=False)
        
        print(f"  -> 处理完成\n")

    except Exception as e:
        print(f"处理文件 {file_name} 时发生错误: {e}\n")

def main():
    # 检查并创建输出文件夹
    if not os.path.exists(OUTPUT_FOLDER):
        try:
            os.makedirs(OUTPUT_FOLDER)
            print(f"成功创建输出文件夹: {OUTPUT_FOLDER}")
        except OSError as e:
            print(f"创建文件夹失败: {e}")
            return
    else:
        print(f"使用现有输出文件夹: {OUTPUT_FOLDER}")

    # 获取目标文件夹下所有的 xlsx 文件
    search_pattern = os.path.join(TARGET_FOLDER, '*.xlsx')
    files = glob.glob(search_pattern)

    count = 0
    for file_path in files:
        file_name = os.path.basename(file_path)
        
        # 关键词过滤逻辑
        if TARGET_KEYWORD in file_name:
            # 防止重复处理已经生成的 'dd' 文件 (以防源文件夹里混入了之前处理过的文件)
            if file_name.endswith('dd.xlsx'):
                continue
                
            # 传入输出目录路径
            process_single_excel(file_path, OUTPUT_FOLDER)
            count += 1
        else:
            pass

    if count == 0:
        print("未找到符合条件的文件。请检查路径或关键词设置。")
    else:
        print(f"所有任务结束，共处理 {count} 个文件。文件已保存至: {OUTPUT_FOLDER}")

if __name__ == '__main__':
    main()