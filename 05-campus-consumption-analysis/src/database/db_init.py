# src/database/db_init.py
import os
import sqlite3
import pandas as pd

def init_db():
    print("初始化数据库...")

    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    clean_path = os.path.join(BASE_DIR, "data", "clean", "clean_data.csv")
    db_path = os.path.join(BASE_DIR, "db", "consume.db")

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute('''CREATE TABLE IF NOT EXISTS consume (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT,
        location TEXT,
        money REAL,
        gender TEXT
    )''')

    df = pd.read_csv(clean_path)
    df.to_sql("consume", conn, if_exists="replace", index=False)

    conn.commit()
    conn.close()
    print("数据库初始化完成！")