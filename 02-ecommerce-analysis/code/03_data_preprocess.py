import pandas as pd
import os
import sys
from datetime import datetime

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from utils import get_data_raw_path, get_data_processed_path

# 原始数据路径配置
DATA_RAW_PATH = get_data_raw_path()
# 预处理后数据保存路径
DATA_PROCESSED_PATH = get_data_processed_path()

# 智能数据源选择：优先使用真实数据，否则使用模拟数据
real_data_path = os.path.join(DATA_RAW_PATH, "UserBehavior真实数据.csv")
simulate_data_path = os.path.join(DATA_RAW_PATH, "模拟用户行为数据.csv")

if os.path.exists(real_data_path):
    raw_data_path = real_data_path
    print(f"检测到真实用户行为数据，使用：{raw_data_path}")
else:
    raw_data_path = simulate_data_path
    print(f"使用模拟用户行为数据：{raw_data_path}")

try:
    # 尝试多种编码方式读取
    encodings_to_try = ['utf-8-sig', 'utf-8', 'gbk', 'latin-1']
    df = None
    
    for encoding in encodings_to_try:
        try:
            df = pd.read_csv(raw_data_path, encoding=encoding, low_memory=False)
            print(f"成功使用 {encoding} 编码读取数据")
            break
        except (UnicodeDecodeError, UnicodeError):
            continue
    
    if df is None:
        print("错误：无法识别文件编码，请检查文件格式")
        exit()
    
    print(f"成功读取原始数据，共 {len(df)} 条记录")
    print("原始数据字段：", df.columns.tolist())
except FileNotFoundError:
    print("未找到用户行为数据！请先运行02_data_simulate.py生成数据或提供UserBehavior真实数据")
    exit()  # 终止程序，避免后续报错

print("\n开始数据预处理...")

# 字段标准化处理（兼容真实数据和模拟数据）
print("\n进行字段标准化...")

# 如果是真实数据，需要重命名字段
if 'goods_id' in df.columns and 'item_id' not in df.columns:
    print("检测到真实数据格式，进行字段转换...")
    df.rename(columns={'goods_id': 'item_id', 'behavior': 'behavior_type'}, inplace=True)
    
    # 清理 timestamp 字段（转换为数值类型）
    df['timestamp'] = pd.to_numeric(df['timestamp'], errors='coerce')
    df = df.dropna(subset=['timestamp'])  # 删除无效的 timestamp
    df['timestamp'] = df['timestamp'].astype(int)
    
    # 生成 behavior_time（可读时间格式）
    df['behavior_time'] = pd.to_datetime(df['timestamp'], unit='s').dt.strftime('%Y-%m-%d %H:%M:%S')
    print(f"  - goods_id → item_id")
    print(f"  - behavior → behavior_type")
    print(f"  - 生成 behavior_time 字段")
    print(f"  - 清理后剩余 {len(df)} 条有效数据")
    
    # 保留额外有用字段（用于后续扩展分析）
    extra_fields = ['sex', 'address', 'device', 'price', 'amount', 'comment']
    available_extra = [f for f in extra_fields if f in df.columns]
    if available_extra:
        print(f"  - 保留额外字段：{available_extra}")

# 验证必需字段是否存在
required_fields = ['user_id', 'item_id', 'category_id', 'behavior_type', 'timestamp']
missing_fields = [f for f in required_fields if f not in df.columns]
if missing_fields:
    print(f"错误：缺少必需字段 {missing_fields}")
    exit()

print("字段标准化完成！")
print("当前数据字段：", df.columns.tolist())

# 3.1 重复值处理
duplicate_count = df.duplicated().sum()
df = df.drop_duplicates()
print(f"删除重复值：{duplicate_count} 条")

# 3.2 缺失值处理
# 只检查核心字段的缺失值，避免误删有效数据
required_for_analysis = ['user_id', 'item_id', 'category_id', 'behavior_type', 'timestamp']
missing_in_required = df[required_for_analysis].isnull().sum().sum()
if missing_in_required > 0:
    df = df.dropna(subset=required_for_analysis)
    print(f"删除核心字段缺失值：{missing_in_required} 条")
else:
    print(f"核心字段无缺失值")

# 对于可选字段，填充默认值而不是删除整行
optional_fill_fields = ['sex', 'address', 'device', 'price', 'amount', 'comment']
for field in optional_fill_fields:
    if field in df.columns:
        if field in ['price', 'amount']:
            df[field] = df[field].fillna(0)  # 价格/金额填0
        elif field == 'comment':
            df[field] = df[field].fillna('')  # 评论填空字符串
        else:
            df[field] = df[field].fillna('未知')  # 其他填'未知'

print(f"可选字段已填充默认值")

# 3.3 时间格式标准化（基于timestamp生成可读时间维度）
# 转换timestamp为datetime格式
df["datetime"] = pd.to_datetime(df["timestamp"], unit="s")
# 提取日期、小时、星期几（便于后续时段/周度分析）
df["date"] = df["datetime"].dt.date
df["hour"] = df["datetime"].dt.hour
df["weekday"] = df["datetime"].dt.weekday  # 0=周一，6=周日

# 3.4 异常值剔除
# （1）动态获取数据的实际时间范围，剔除明显异常的时间数据
min_date = df["date"].min()
max_date = df["date"].max()
print(f"\n数据时间范围：{min_date} 至 {max_date}")

# 检查时间跨度是否合理（不超过1年）
time_span = (pd.to_datetime(max_date) - pd.to_datetime(min_date)).days
if time_span > 365:
    print(f"警告：数据时间跨度过大（{time_span}天），可能存在异常数据")

# （2）剔除行为类型异常值（仅保留pv/fav/cart/buy）
valid_behavior = ["pv", "fav", "cart", "buy"]
invalid_behaviors = df[~df["behavior_type"].isin(valid_behavior)]["behavior_type"].unique()
if len(invalid_behaviors) > 0:
    print(f"发现异常行为类型：{invalid_behaviors}，将被剔除")
df = df[df["behavior_type"].isin(valid_behavior)]
print(f"剔除异常值后剩余：{len(df)} 条记录")

# 3.5 字段精简（保留核心字段+有用的额外字段）
core_fields = ["user_id", "item_id", "category_id", "behavior_type",
               "timestamp", "datetime", "date", "hour", "weekday"]

# 如果有额外的有用字段，也保留下来
optional_fields = ['sex', 'address', 'device', 'price', 'amount']
available_optional = [f for f in optional_fields if f in df.columns]

final_fields = core_fields + available_optional
df = df[final_fields]

print(f"\n最终保留字段：{final_fields}")

# 检查 amount 字段是否存在，如果不存在则创建默认值
if 'amount' not in df.columns:
    print("警告：未检测到 amount 字段，将为购买行为添加默认金额")
    # 为购买行为生成随机金额（20-200元之间）
    import random
    df['amount'] = df.apply(
        lambda row: round(random.uniform(20, 200), 2) if row['behavior_type'] == 'buy' else 0.0,
        axis=1
    )
    print("已为购买行为生成模拟金额数据")

processed_save_path = os.path.join(DATA_PROCESSED_PATH, "清洗后用户行为数据.csv")
df.to_csv(processed_save_path, index=False, encoding="utf-8-sig")

print("\n数据预处理完成！")
print(f"最终有效数据条数：{len(df)}")
print(f"预处理后数据已保存至：{processed_save_path}")
print("\n预处理后数据前5行预览：")
print(df.head())

print("\n=== 基础统计信息 ===")
print(f"用户数量：{df['user_id'].nunique()}")
print(f"商品数量：{df['item_id'].nunique()}")
print(f"行为类型分布：")
behavior_dist = df["behavior_type"].value_counts()
for behavior, count in behavior_dist.items():
    print(f"  - {behavior}：{count} 条（占比 {count/len(df)*100:.2f}%）")