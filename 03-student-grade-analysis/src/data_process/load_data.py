import pandas as pd
import sqlite3
import os

def load_and_clean_data(file_path):
    """加载并清洗成绩数据（支持 Excel/CSV）"""
    try:
        # 读取文件
        if file_path.endswith('.csv'):
            df = pd.read_csv(file_path, encoding='utf-8')
        elif file_path.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(file_path)
        else:
            raise ValueError("仅支持 CSV / Excel 格式文件")

        # 清洗统计
        original_rows = len(df)
        print(f"\n原始数据：{original_rows} 行")

        # 删除全空行
        df_before_dedup = len(df)
        df = df.dropna(how='all')
        empty_rows = df_before_dedup - len(df)
        print(f"删除全空行：{empty_rows} 条")

        # 删除重复行
        df_before_dedup = len(df)
        df = df.drop_duplicates()
        duplicate_rows = df_before_dedup - len(df)
        print(f"删除重复行：{duplicate_rows} 条")

        score_cols = [col for col in df.columns if '成绩' in col]

        # 统计修正情况
        total_negative = 0
        total_over100 = 0

        for col in score_cols:
            df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # 统计负数
            negative_count = (df[col] < 0).sum()
            total_negative += negative_count
            df.loc[df[col] < 0, col] = 0
            
            # 统计超满分
            over100_count = (df[col] > 100).sum()
            total_over100 += over100_count
            df.loc[df[col] > 100, col] = 100
            
            # 填充缺失值
            df[col] = df[col].fillna(df[col].mean())

        print(f"修正负数成绩：{total_negative} 个")
        print(f"修正超满分成绩：{total_over100} 个")
        print(f"清洗后数据：{len(df)} 行")
        print(f"有效数据保留率：{len(df)/original_rows*100:.1f}%")

        # 保存到 SQLite 数据库
        db_path = './data/学生成绩.db'
        conn = sqlite3.connect(db_path)
        df.to_sql('成绩数据', conn, if_exists='replace', index=False)
        conn.close()
        print(f"✓ 数据已保存至 SQLite 数据库")

        return df

    except Exception as e:
        print(f"错误：{e}")
        return None

def load_from_database():
    """从 SQLite 数据库加载数据"""
    db_path = './data/学生成绩.db'
    
    if not os.path.exists(db_path):
        return None
    
    try:
        conn = sqlite3.connect(db_path)
        df = pd.read_sql('SELECT * FROM 成绩数据', conn)
        conn.close()
        return df
    except Exception as e:
        return None
