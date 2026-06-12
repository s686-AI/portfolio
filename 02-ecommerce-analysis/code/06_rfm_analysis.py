import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from utils import set_chinese_font, get_data_processed_path, get_data_raw_path, get_figures_path, get_tables_path

# 路径配置
DATA_PROCESSED_PATH = get_data_processed_path()
DATA_RAW_PATH = get_data_raw_path()
RESULTS_FIGURES_PATH = get_figures_path()
RESULTS_TABLES_PATH = get_tables_path()

try:
    processed_data_path = os.path.join(DATA_PROCESSED_PATH, "清洗后用户行为数据.csv")
    df = pd.read_csv(processed_data_path, encoding="utf-8-sig")
    df["datetime"] = pd.to_datetime(df["datetime"])
    df["date"] = pd.to_datetime(df["date"])
    print(f"成功读取预处理后数据，共 {len(df)} 条记录")
except FileNotFoundError:
    print("未找到清洗后用户行为数据！请先运行 03_data_preprocess.py 生成数据")
    exit()

# 初始化中文显示
set_chinese_font()

# 数据预处理：构建 RFM 分析基础数据
print("\n=== 开始 RFM 分析数据准备 ===")
# 筛选购买记录
purchase_df = df[df['behavior_type'] == 'buy'].copy()
if len(purchase_df) == 0:
    print("无购买行为数据！无法进行 RFM 分析，请检查数据是否包含购买行为")
    exit()

# 确保日期字段正确转换
purchase_df['date'] = pd.to_datetime(purchase_df['date'])

# 获取消费金额（优先使用已有字段）
if 'amount' in purchase_df.columns and purchase_df['amount'].sum() > 0:
    print("检测到数据中已有消费金额字段，直接使用")
    purchase_df["amount"] = purchase_df["amount"].fillna(0)
else:
    print("数据中无有效消费金额，尝试从商品数据匹配...")
    product_df = pd.read_csv(os.path.join(DATA_RAW_PATH, "图书电商爬取数据.csv"), encoding="utf-8-sig")
    product_df["item_id"] = ["item_" + str(i) for i in range(1, len(product_df) + 1)]
    price_map = dict(zip(product_df["item_id"], product_df["price"]))
    purchase_df["amount"] = purchase_df["item_id"].map(price_map).fillna(0)

# 定义分析基准日期（使用最新购买日期作为参考点）
now = purchase_df['date'].max()
reference_date = now + pd.Timedelta(days=1)
print(f"分析基准日期：{reference_date.date()}")

# 以 user_id 分组计算 R, F, M 指标
rfm = purchase_df.groupby('user_id').agg({
    'date': lambda x: (reference_date - x.max()).days,  # R：最近一次购买距今天数
    'behavior_type': 'count',                           # F：购买频次
    'amount': 'sum'                                     # M：消费总金额
}).rename(columns={
    'date': 'R',
    'behavior_type': 'F',
    'amount': 'M'
}).reset_index()

print(f"RFM 指标计算完成，共 {len(rfm)} 个有购买行为的用户")
print("RFM 指标前 5 行：")
print(rfm.head())

# RFM 分箱（使用 rank 方法处理重复值）
rfm["R_score"] = pd.qcut(rfm["R"].rank(method="first"), q=3, labels=[1, 2, 3]).astype(int)
rfm["F_score"] = pd.qcut(rfm["F"].rank(method="first"), q=3, labels=[3, 2, 1]).astype(int)
rfm["M_score"] = pd.qcut(rfm["M"].rank(method="first"), q=3, labels=[3, 2, 1]).astype(int)

print("\n分箱后各档位用户数：")
print(f"R_score 分布：{dict(rfm['R_score'].value_counts().sort_index())}")
print(f"F_score 分布：{dict(rfm['F_score'].value_counts().sort_index())}")
print(f"M_score 分布：{dict(rfm['M_score'].value_counts().sort_index())}")

# 用户分层（经典 8 类分层模型）
def user_segment(row):
    r = row["R_score"]
    f = row["F_score"]
    m = row["M_score"]

    if r == 1 and f == 1 and m == 1:
        return "重要价值客户"
    elif r == 1 and f == 3 and m == 1:
        return "重要发展客户"
    elif r == 3 and f == 1 and m == 1:
        return "重要保持客户"
    elif r == 3 and f == 3 and m == 1:
        return "重要挽留客户"
    elif r == 1 and f == 1 and m == 3:
        return "一般价值客户"
    elif r == 1 and f == 3 and m == 3:
        return "一般发展客户"
    elif r == 3 and f == 1 and m == 3:
        return "一般保持客户"
    else:
        return "一般挽留客户"

rfm["user_segment"] = rfm.apply(user_segment, axis=1)

# 保存 RFM 分析结果
rfm_full_path = os.path.join(RESULTS_TABLES_PATH, "RFM 用户分层详细数据.csv")
rfm.to_csv(rfm_full_path, index=False, encoding="utf-8-sig")

segment_count = rfm["user_segment"].value_counts().reset_index()
segment_count.columns = ["用户分层", "用户数量"]
segment_count["占比 (%)"] = round(segment_count["用户数量"] / segment_count["用户数量"].sum() * 100, 2)

segment_path = os.path.join(RESULTS_TABLES_PATH, "RFM 用户分层统计.csv")
segment_count.to_csv(segment_path, index=False, encoding="utf-8-sig")

print(f"\nRFM 分析结果已保存至：{rfm_full_path}")
print(f"用户分层统计已保存至：{segment_path}")
print("\n用户分层统计：")
print(segment_count)

plt.figure(figsize=(16, 10), dpi=100, facecolor='white')
colors = ["#ff9999", "#66b3ff", "#99ff99", "#ffcc99", "#ff99cc", "#c2c2f0", "#ffb3e6", "#c4e17f"]

# 提取数据，按占比排序（大切片在前，小切片在后，避免重叠）
segment_count_sorted = segment_count.sort_values("用户数量", ascending=False).reset_index(drop=True)
sizes = segment_count_sorted["用户数量"]
labels = segment_count_sorted["用户分层"]
percentages = segment_count_sorted["占比 (%)"]

# 绘制饼图，只保留大切片的百分比，极小切片隐藏百分比
wedges, texts, autotexts = plt.pie(
    sizes,
    labels=None,
    colors=colors,
    autopct=lambda pct: f"{pct:.1f}%" if pct >= 1 else "",  # 小于1%的切片不显示百分比
    startangle=90,
    pctdistance=0.85,
    wedgeprops={"edgecolor": "white", "linewidth": 2},
    textprops={"fontsize": 11, "weight": "bold"}
)


for i, (wedge, pct) in enumerate(zip(wedges, percentages)):
    if pct < 1:
        # 获取切片中心角度
        ang = (wedge.theta2 + wedge.theta1) / 2
        if i == len(wedges) - 1:
            x = wedge.r * 1.1 * np.cos(np.deg2rad(ang))
            y = wedge.r * 1.03 * np.sin(np.deg2rad(ang))
        else:
            x = wedge.r * 1.1 * np.cos(np.deg2rad(ang))
            y = wedge.r * 1.06 * np.sin(np.deg2rad(ang))
        # 添加标签
        plt.text(x, y, f"{pct:.1f}%", ha="center", va="center", fontsize=10, weight="bold")

# 右侧图例
plt.legend(
    wedges,
    labels,
    loc="center left",
    bbox_to_anchor=(1, 0.5),
    fontsize=12,
    title="用户分层",
    title_fontsize=13
)

plt.title("RFM 用户分层分布饼图", fontsize=16, pad=25, weight="bold")
plt.axis("equal")
plt.tight_layout()

pie_path = os.path.join(RESULTS_FIGURES_PATH, "RFM 用户分层饼图.png")
plt.savefig(pie_path, dpi=300, bbox_inches="tight")
plt.close()
print(f"RFM 分层饼图已保存至：{pie_path}")
# 9.2 绘制 RFM 指标散点图
plt.figure(figsize=(12, 8))

# 归一化 M 值用于点大小（避免点过大或过小）
m_normalized = (rfm["M"] - rfm["M"].min()) / (rfm["M"].max() - rfm["M"].min()) * 300 + 50

scatter = plt.scatter(
    rfm["R"], rfm["F"],
    s=m_normalized,
    c=rfm["R_score"],
    cmap="RdYlBu_r",
    alpha=0.6,
    edgecolors="white",
    linewidth=0.5
)
plt.colorbar(scatter, label="R 得分（1=最近，3=最远）")
plt.title("RFM 指标散点图（R-F，点大小代表消费金额M）", fontsize=14, pad=15, fontweight='bold')
plt.xlabel("R（最近购买天数）", fontsize=11, labelpad=10)
plt.ylabel("F（购买频次）", fontsize=11, labelpad=10)
plt.grid(alpha=0.3, linestyle='--')
plt.tight_layout()

scatter_path = os.path.join(RESULTS_FIGURES_PATH, "RFM 指标散点图.png")
plt.savefig(scatter_path, dpi=300, bbox_inches="tight")
plt.close()
print(f"RFM 指标散点图已保存至：{scatter_path}")

# 输出 RFM 分析核心结论
print("\n=== RFM 分析核心结论 ===")
core_segment = segment_count[segment_count["用户分层"] == "重要价值客户"]
core_users = core_segment["用户数量"].values[0] if len(core_segment) > 0 else 0
core_ratio = core_segment["占比 (%)"].values[0] if len(core_segment) > 0 else 0.0

retain_segment = segment_count[segment_count["用户分层"] == "重要挽留客户"]
retain_users = retain_segment["用户数量"].values[0] if len(retain_segment) > 0 else 0
retain_ratio = retain_segment["占比 (%)"].values[0] if len(retain_segment) > 0 else 0.0

print(f"1. 核心价值用户：共 {core_users} 人（占比 {core_ratio}%），是平台核心营收来源，需重点维护；")
print(f"2. 待挽留用户：共 {retain_users} 人（占比 {retain_ratio}%），购买频次低但消费金额高，可通过优惠券召回；")
print(f"3. RFM 均值：R={rfm['R'].mean():.1f} 天，F={rfm['F'].mean():.1f} 次，M={rfm['M'].mean():.2f} 元；")
print(f"4. 运营建议：对「重要价值客户」提供专属服务，对「重要发展客户」推送个性化商品，对「重要挽留客户」发放满减优惠券。")

# 复购率分析
print("\n=== 用户复购率分析 ===")
buy_user = df[df["behavior_type"] == "buy"].groupby("user_id").size()
repeat_user = (buy_user >= 2).sum()
buy_user_count = buy_user.count()
repeat_rate = repeat_user / buy_user_count * 100 if buy_user_count > 0 else 0

print(f"购买用户数：{buy_user_count}")
print(f"复购用户数：{repeat_user}")
print(f"复购率：{repeat_rate:.2f}%")

rep = pd.DataFrame([{
    "购买用户数": buy_user_count,
    "复购用户数": repeat_user,
    "复购率 (%)": round(repeat_rate, 2)
}])
rep.to_csv(os.path.join(RESULTS_TABLES_PATH, "复购率统计.csv"), index=False, encoding="utf-8-sig")

# 用户活跃度画像
user_act = df.groupby("user_id").size()
high_act = (user_act >= 30).sum()
mid_act = ((user_act >= 10) & (user_act < 30)).sum()
low_act = (user_act < 10).sum()

user_img = pd.DataFrame({
    "用户分层": ["高活跃", "中活跃", "低活跃"],
    "用户数": [high_act, mid_act, low_act]
})
user_img.to_csv(os.path.join(RESULTS_TABLES_PATH, "用户活跃度画像.csv"), index=False, encoding="utf-8-sig")
print("用户画像 & 复购率 生成完成！")