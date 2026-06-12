# src/data_process/clean_data.py
import os
import pandas as pd

def run_clean():
    print("开始数据清洗与校园场景映射...")

    # 1. 自动获取项目根目录，保证路径永远正确
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    raw_path = os.path.join(BASE_DIR, "data", "raw", "data_clean.csv")
    clean_path = os.path.join(BASE_DIR, "data", "clean", "clean_data.csv")

    # 2. 读取原始数据
    df = pd.read_csv(raw_path)
    print(f"原始数据共 {len(df)} 条")

    # 3. 通用数据清洗
    df = df.drop_duplicates()  # 去重
    df = df.dropna(subset=["user_id", "price", "category_code"])  # 删除关键字段为空的数据
    df = df[df["price"] > 0]  # 过滤无效金额（≤0）

    # 4. 字段重命名，适配校园消费主题
    df = df.rename(columns={
        "user_id": "student_id",
        "price": "money",
        "category_code": "location",
        "sex": "gender"
    })

    # 5. 核心：把电商商品类别映射成校园消费场所
    def map_location(loc):
        if pd.isna(loc) or loc == "R":
            return "食堂/其他"
        elif "electronics" in loc:
            return "校园数码店"
        elif "appliances" in loc:
            return "校园超市"
        elif "clothing" in loc or "kids" in loc or "stationery" in loc:
            return "校园文具/服装店"
        elif "medicine" in loc:
            return "校园药店"
        elif "sport" in loc or "tools" in loc:
            return "校园体育用品店"
        else:
            return "其他校园场所"

    df["location"] = df["location"].apply(map_location)

    # 6. 性别字段映射（把0/1改成男/女，更直观）
    if "gender" in df.columns:
        df["gender"] = df["gender"].replace({0: "男", 1: "女"})
        print("性别分布统计：")
        print(df["gender"].value_counts())
    else:
        print("无法生成性别分析图表")

    # 7. 保存清洗后的数据
    df.to_csv(clean_path, index=False, encoding="utf-8-sig")
    print(f"数据清洗完成！清洗后共 {len(df)} 条，已保存到 data/clean/clean_data.csv")
    print("数据已映射为校园消费场景，后续图表将直接使用这些名称！")