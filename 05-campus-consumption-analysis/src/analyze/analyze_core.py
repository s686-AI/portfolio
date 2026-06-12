# src/analyze/analyze_core.py
import os
import pandas as pd

def run_analyze():
    print("开始数据分析...")

    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    clean_path = os.path.join(BASE_DIR, "data", "clean", "clean_data.csv")
    report_path = os.path.join(BASE_DIR, "output", "reports", "result.csv")

    df = pd.read_csv(clean_path)

    local_sum = df.groupby("location")["money"].sum()
    print("\n各场所消费金额：")
    print(local_sum)

    if "gender" in df.columns:
        gender_sum = df.groupby("gender")["money"].sum()
        print("\n男女消费：")
        print(gender_sum)

    local_sum.to_csv(report_path, encoding="utf-8-sig")
    print("分析完成！")