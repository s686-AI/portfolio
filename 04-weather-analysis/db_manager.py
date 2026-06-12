"""
数据库管理模块
用于管理天气数据的 SQLite 数据库存储
"""
import sqlite3
import pandas as pd
from datetime import datetime
import os

# 数据库文件路径
DB_PATH = "weather.db"

def get_connection():
    """获取数据库连接"""
    conn = sqlite3.connect(DB_PATH)
    return conn

def init_database():
    """初始化数据库，创建表结构"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # 创建天气数据表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS weather_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL UNIQUE,
            max_temp REAL,
            min_temp REAL,
            avg_temp REAL,
            humidity REAL,
            precipitation REAL,
            wind_speed REAL,
            wind_direction TEXT,
            temp_range REAL,
            aqi INTEGER,
            created_time TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 创建索引，加快查询速度
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_date ON weather_data(date)')
    
    conn.commit()
    conn.close()
    print("数据库初始化完成！")

def insert_weather_data(df):
    """
    插入天气数据到数据库
    参数:
        df: DataFrame，包含天气数据
    """
    if df is None or df.empty:
        print("没有数据可插入！")
        return
    
    conn = get_connection()
    cursor = conn.cursor()
    
    inserted_count = 0
    skipped_count = 0
    
    for _, row in df.iterrows():
        try:
            # 检查是否已存在该日期的数据
            cursor.execute('SELECT id FROM weather_data WHERE date = ?', 
                          (row['日期'].strftime('%Y-%m-%d'),))
            existing = cursor.fetchone()
            
            if existing:
                # 更新现有记录
                cursor.execute('''
                    UPDATE weather_data SET
                        max_temp = ?,
                        min_temp = ?,
                        avg_temp = ?,
                        humidity = ?,
                        precipitation = ?,
                        wind_speed = ?,
                        wind_direction = ?,
                        temp_range = ?,
                        aqi = ?
                    WHERE date = ?
                ''', (
                    row['最高气温'],
                    row['最低气温'],
                    row['平均气温'],
                    row['湿度'],
                    row['降水量'],
                    row['风速'],
                    row['风向'],
                    row.get('气温日较差', 0),
                    row.get('AQI', None),
                    row['日期'].strftime('%Y-%m-%d')
                ))
                skipped_count += 1
            else:
                # 插入新记录
                cursor.execute('''
                    INSERT INTO weather_data (
                        date, max_temp, min_temp, avg_temp, humidity,
                        precipitation, wind_speed, wind_direction, temp_range, aqi
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    row['日期'].strftime('%Y-%m-%d'),
                    row['最高气温'],
                    row['最低气温'],
                    row['平均气温'],
                    row['湿度'],
                    row['降水量'],
                    row['风速'],
                    row['风向'],
                    row.get('气温日较差', 0),
                    row.get('AQI', None)
                ))
                inserted_count += 1
                
        except Exception as e:
            print(f"插入数据失败：{row.get('日期', '未知日期')} - {e}")
    
    conn.commit()
    conn.close()
    print(f"数据保存完成：新增 {inserted_count} 条，更新 {skipped_count} 条")

def get_all_data():
    """
    获取所有天气数据
    返回:
        DataFrame 包含所有天气数据
    """
    conn = get_connection()
    df = pd.read_sql_query('SELECT * FROM weather_data ORDER BY date', conn)
    # 将英文列名映射回中文
    column_mapping = {
        'date': '日期',
        'max_temp': '最高气温',
        'min_temp': '最低气温',
        'avg_temp': '平均气温',
        'humidity': '湿度',
        'precipitation': '降水量',
        'wind_speed': '风速',
        'wind_direction': '风向',
        'temp_range': '气温日较差',
        'aqi': 'AQI',
        'created_time': '创建时间'
    }
    df = df.rename(columns=column_mapping)
    conn.close()
    return df

def get_data_by_date_range(start_date, end_date):
    """
    按日期范围查询数据
    参数:
        start_date: 开始日期，格式 'YYYY-MM-DD'
        end_date: 结束日期，格式 'YYYY-MM-DD'
    返回:
        DataFrame 包含查询结果
    """
    conn = get_connection()
    query = '''
        SELECT * FROM weather_data 
        WHERE date BETWEEN ? AND ?
        ORDER BY date
    '''
    df = pd.read_sql_query(query, conn, params=(start_date, end_date))
    # 将英文列名映射回中文
    column_mapping = {
        'date': '日期',
        'max_temp': '最高气温',
        'min_temp': '最低气温',
        'avg_temp': '平均气温',
        'humidity': '湿度',
        'precipitation': '降水量',
        'wind_speed': '风速',
        'wind_direction': '风向',
        'temp_range': '气温日较差',
        'aqi': 'AQI',
        'created_time': '创建时间'
    }
    df = df.rename(columns=column_mapping)
    conn.close()
    return df

def get_latest_data(days=7):
    """
    获取最近 N 天的数据
    参数:
        days: 天数，默认 7 天
    返回:
        DataFrame 包含最近 N 天数据
    """
    conn = get_connection()
    query = '''
        SELECT * FROM weather_data 
        ORDER BY date DESC 
        LIMIT ?
    '''
    df = pd.read_sql_query(query, conn, params=(days,))
    # 将英文列名映射回中文
    column_mapping = {
        'date': '日期',
        'max_temp': '最高气温',
        'min_temp': '最低气温',
        'avg_temp': '平均气温',
        'humidity': '湿度',
        'precipitation': '降水量',
        'wind_speed': '风速',
        'wind_direction': '风向',
        'temp_range': '气温日较差',
        'aqi': 'AQI',
        'created_time': '创建时间'
    }
    df = df.rename(columns=column_mapping)
    conn.close()
    return df.sort_values('日期')

def get_monthly_statistics(year=None):
    """
    获取月度统计数据
    参数:
        year: 年份，如 2024（可选）
    返回:
        DataFrame 包含月度统计
    """
    conn = get_connection()
    
    if year:
        query = '''
            SELECT 
                strftime('%m', date) as 月份，
                ROUND(AVG(avg_temp), 2) as 月均温，
                ROUND(MAX(max_temp), 2) as 最高温，
                ROUND(MIN(min_temp), 2) as 最低温，
                ROUND(SUM(precipitation), 2) as 总降水量，
                ROUND(AVG(humidity), 2) as 平均湿度，
                COUNT(*) as 天数
            FROM weather_data
            WHERE strftime('%Y', date) = ?
            GROUP BY strftime('%Y', date), strftime('%m', date)
            ORDER BY 月份
        '''
        df = pd.read_sql_query(query, conn, params=(str(year),))
    else:
        query = '''
            SELECT 
                strftime('%m', date) as 月份，
                ROUND(AVG(avg_temp), 2) as 月均温，
                ROUND(MAX(max_temp), 2) as 最高温，
                ROUND(MIN(min_temp), 2) as 最低温，
                ROUND(SUM(precipitation), 2) as 总降水量，
                ROUND(AVG(humidity), 2) as 平均湿度，
                COUNT(*) as 天数
            FROM weather_data
            GROUP BY strftime('%m', date)
            ORDER BY 月份
        '''
        df = pd.read_sql_query(query, conn)
    
    conn.close()
    return df

def export_to_csv(filename="weather_data_export.csv"):
    """
    导出数据库数据为 CSV 文件
    参数:
        filename: 导出的文件名
    """
    df = get_all_data()
    if not df.empty:
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        print(f"数据已导出到：{filename}")
    else:
        print("数据库中没有数据可导出！")

def import_csv_to_database(csv_file="shunde.csv"):
    """
    将 CSV 文件数据导入数据库
    参数:
        csv_file: CSV 文件路径
    """
    try:
        # 读取 CSV 文件
        df = pd.read_csv(csv_file, encoding="utf-8-sig")
        print(f"读取 {csv_file}，共 {len(df)} 条记录")
        
        # 数据清洗和转换
        df["日期"] = pd.to_datetime(df["日期"])
        df["最高气温"] = pd.to_numeric(df["最高气温"], errors="coerce")
        df["最低气温"] = pd.to_numeric(df["最低气温"], errors="coerce")
        df["平均气温"] = pd.to_numeric(df["平均气温"], errors="coerce")
        
        # 计算气温日较差
        df["气温日较差"] = df["最高气温"] - df["最低气温"]
        
        # shunde.csv 可能没有这些字段，需要添加默认值
        if "湿度" not in df.columns:
            df["湿度"] = 0.0
        if "降水量" not in df.columns:
            df["降水量"] = 0.0
        if "风速" not in df.columns:
            df["风速"] = 0.0
        if "AQI" not in df.columns:
            df["AQI"] = 0
        
        # 插入数据库
        insert_weather_data(df)
        print(f"成功从 {csv_file} 导入数据到数据库")
        
    except FileNotFoundError:
        print(f"文件不存在：{csv_file}")
    except Exception as e:
        print(f"导入 CSV 数据失败：{e}")

def export_database_to_csv(filename="weather_data_export.csv"):
    """
    导出数据库所有数据为 CSV 文件
    参数:
        filename: 导出的文件名
    """
    df = get_all_data()
    if not df.empty:
        df.to_csv(filename, index=False, encoding="utf-8-sig")
        print(f"数据已导出到：{filename}（共 {len(df)} 条记录）")
    else:
        print("数据库中没有数据可导出！")

def save_api_data_to_csv(df, filename=None):
    """
    保存 API 获取的数据到独立的 CSV 文件
    参数:
        df: DataFrame 包含 API 数据
        filename: 文件名，如果为空则自动生成
    """
    if df is None or df.empty:
        print("没有数据可保存！")
        return
    
    if filename is None:
        # 自动生成文件名：weather_YYYYMMDD_HHMMSS.csv
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"weather_{timestamp}.csv"
    
    df.to_csv(filename, index=False, encoding="utf-8-sig")
    print(f"API 数据已保存到：{filename}（共 {len(df)} 条记录）")

def get_data_count():
    """获取数据库中的数据总量"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM weather_data')
    count = cursor.fetchone()[0]
    conn.close()
    return count

def clear_database():
    """清空数据库中的所有数据"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM weather_data')
    conn.commit()
    conn.close()
    print("数据库已清空！")

# 初始化数据库（模块导入时自动执行）
if __name__ == "__main__":
    init_database()
    print(f"当前数据库中的记录数：{get_data_count()}")
