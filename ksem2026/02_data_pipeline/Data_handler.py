# Data_handler.py
import os
import traceback

print("=" * 60)
print(">>> Data_handler.py Starting...")
print("=" * 60)

script_dir = os.path.dirname(os.path.abspath(__file__))

file_paths = [
    os.path.join(script_dir, 'data2020'),
    os.path.join(script_dir, 'data2021'),
    os.path.join(script_dir, 'data2022'),
    os.path.join(script_dir, 'data2023'),
    os.path.join(script_dir, 'data2024'),
    os.path.join(script_dir, 'data2025'),
]


def main():
    import Normal_data_conducted_real as cond
    
    def read_mooc(folder_path):
        # 精简版 cond_jointdata_MOOC_Universal 的等价分流：
        # 2020/2021 使用旧表头逻辑，2022+ 使用新表头逻辑。
        if '2020' in folder_path or '2021' in folder_path:
            return cond.cond_jointdata_MOOC(folder_path)
        return cond.cond_jointdata_MOOC_22_23(folder_path)
    
    base_output = os.path.join(script_dir, 'result_20_25')
    os.makedirs(base_output, exist_ok=True)
    
    print(f"Output: {os.path.abspath(base_output)}")
    print()
    
    success_count = 0
    
    for folder_path in file_paths:
        year_name = os.path.basename(folder_path)
        print("=" * 50)
        print(f"Processing: {year_name}")
        print("=" * 50)
        
        if not os.path.exists(folder_path):
            print(f"  [SKIP] Folder not found")
            continue
        
        mooc_path = os.path.join(folder_path, 'MOOC')
        if not os.path.exists(mooc_path):
            print(f"  [SKIP] MOOC folder not found")
            continue
        
        xlsx_files = [f for f in os.listdir(mooc_path) if f.endswith('.xlsx') and not f.startswith('~$')]
        if not xlsx_files:
            print(f"  [SKIP] No xlsx files")
            continue
        
        try:
            print("  Reading MOOC data...")
            df = read_mooc(folder_path)
            
            if df.empty:
                print(f"  [ERROR] No data extracted")
                continue
            
            # 输出目录
            save_dir = os.path.join(base_output, year_name)
            os.makedirs(save_dir, exist_ok=True)
            
            # 生成阶段数据
            print("  Generating phase files...")
            cond.cond_all_LELS_forJieduanxing_v20(df, folder_path, save_dir)
            
            success_count += 1
            
        except Exception as e:
            print(f"  [ERROR] {e}")
            traceback.print_exc()
        
        print()
    
    print("=" * 60)
    print(f"Completed: {success_count}/{len(file_paths)} folders processed")
    print("=" * 60)


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"CRITICAL ERROR: {e}")
        traceback.print_exc()