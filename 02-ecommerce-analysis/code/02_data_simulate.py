# 02_data_simulate.py - 模拟电商用户行为数据
import pandas as pd
import random
import os
import sys
from datetime import datetime, timedelta

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from utils import get_data_raw_path

# 原始商品数据路径（爬取的图书数据）
DATA_RAW_PATH = get_data_raw_path()

try:
    # 读取标准路径的图书电商数据
    product_df = pd.read_csv(
        os.path.join(DATA_RAW_PATH, "图书电商爬取数据.csv"),
        encoding="utf-8-sig"
    )
    print(f"成功读取商品数据，共 {len(product_df)} 条商品记录")
except FileNotFoundError:
    print("未找到爬取的商品数据！请先运行 01_data_crawl.py生成数据")
    exit()

# 为商品生成唯一 ID（模拟电商商品 ID）
product_df["item_id"] = ["item_" + str(i) for i in range(1, len(product_df) + 1)]

# 确保至少有10个商品用于分析
if len(product_df) < 10:
    # 如果原始商品不足10个，补充模拟商品
    missing_count = 10 - len(product_df)
    print(f"原始商品数据不足10个，将补充{missing_count}个模拟商品")
    
    additional_rows = []
    for i in range(missing_count):
        additional_rows.append({
            "product_name": f"模拟商品_{len(product_df) + i + 1}",
            "category": "补充类别",
            "price": random.uniform(10, 100),
            "rating": random.randint(1, 5),
            "description": f"这是模拟商品{len(product_df) + i + 1}的描述"
        })
    
    # 使用 pd.concat 替代 append
    product_df = pd.concat([product_df, pd.DataFrame(additional_rows)], ignore_index=True)
    
    # 重新生成商品ID
    product_df["item_id"] = ["item_" + str(i) for i in range(1, len(product_df) + 1)]
    print(f"商品总数已补充至：{len(product_df)}个")

# 基础参数配置
USER_NUM = 500  # 模拟500个用户
BEHAVIOR_NUM = 20000  # 模拟2万条用户行为
START_DATE = datetime(2026, 3, 1)  # 行为起始时间
END_DATE = datetime(2026, 3, 10)  # 行为结束时间

# 行为类型及权重
BEHAVIOR_TYPES = ["pv", "fav", "cart", "buy"]
BEHAVIOR_WEIGHTS = [0.8, 0.05, 0.1, 0.05]  # 点击80%、收藏5%、加购10%、购买5%

# 3.2 生成模拟数据
behavior_data = []
product_ids = product_df["item_id"].tolist()  # 商品ID列表
user_ids = ["user_" + str(i) for i in range(1, USER_NUM + 1)]  # 用户ID列表

print(f"使用{len(product_ids)}个商品进行模拟...")
print("开始生成用户行为模拟数据...")
for _ in range(BEHAVIOR_NUM):
    # 随机选择用户、商品、行为类型
    user_id = random.choice(user_ids)
    item_id = random.choice(product_ids)
    behavior_type = random.choices(BEHAVIOR_TYPES, weights=BEHAVIOR_WEIGHTS)[0]

    # 随机生成行为时间戳（转换为秒级）
    random_seconds = random.randint(0, int((END_DATE - START_DATE).total_seconds()))
    behavior_time = START_DATE + timedelta(seconds=random_seconds)
    timestamp = int(behavior_time.timestamp())

    # 补充商品分类（从商品数据中匹配）
    category_id = product_df[product_df["item_id"] == item_id]["rating"].values[0]
    category_id = f"cate_{int(category_id)}"  # 转换为分类ID格式
    
    # 获取商品价格（仅购买行为记录金额）
    amount = 0.0
    if behavior_type == 'buy':
        product_price = product_df[product_df["item_id"] == item_id]["price"].values[0]
        amount = float(product_price)

    # 存入列表
    behavior_data.append({
        "user_id": user_id,
        "item_id": item_id,
        "category_id": category_id,
        "behavior_type": behavior_type,
        "timestamp": timestamp,
        "behavior_time": behavior_time.strftime("%Y-%m-%d %H:%M:%S"),  # 可读时间
        "amount": amount  # 交易金额（非购买行为为0）
    })

behavior_df = pd.DataFrame(behavior_data)
save_path = os.path.join(DATA_RAW_PATH, "模拟用户行为数据.csv")
behavior_df.to_csv(save_path, index=False, encoding="utf-8-sig")

print(f"模拟数据生成完成！")
print(f"共生成 {len(behavior_df)} 条用户行为记录")
print(f"包含商品数量：{len(product_ids)}个")
print(f"数据已保存至：{save_path}")
print("\n数据前5行预览：")
print(behavior_df.head())