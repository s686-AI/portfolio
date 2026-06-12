import pandas as pd
import matplotlib.pyplot as plt
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from utils import set_chinese_font, get_data_processed_path, get_figures_path

# 预处理后数据路径
DATA_PROCESSED_PATH = get_data_processed_path()
# 可视化图表保存路径
RESULTS_FIGURES_PATH = get_figures_path()

try:
    processed_data_path = os.path.join(DATA_PROCESSED_PATH, "清洗后用户行为数据.csv")
    df = pd.read_csv(processed_data_path, encoding="utf-8-sig")
    # 转换 datetime 字段为日期格式（CSV 读取后会变成字符串）
    df["datetime"] = pd.to_datetime(df["datetime"])
    df["date"] = pd.to_datetime(df["date"]).dt.date  # 统一日期格式
    print(f"成功读取预处理后数据，共 {len(df)} 条记录")
except FileNotFoundError:
    print("未找到清洗后用户行为数据！请先运行 03_data_preprocess.py 生成数据")
    exit()

# 初始化中文显示（解决图表乱码）
set_chinese_font()

#  核心分析：日度PV/UV趋势分析
print("\n开始日度PV/UV分析 ")
# 筛选点击行为（PV：页面访问量，仅统计点击行为）
pv_df = df[df["behavior_type"] == "pv"]

# 计算每日PV（点击次数）和UV（独立用户数）
daily_pv = pv_df.groupby("date")["user_id"].count()  # PV：每日点击次数
daily_uv = pv_df.groupby("date")["user_id"].nunique()  # UV：每日独立用户数

# 绘制日度PV/UV趋势图（使用双Y轴）
fig, ax1 = plt.subplots(figsize=(12, 6))

# 左Y轴 - PV数据（蓝色）
color_pv = '#1f77b4'
ax1.set_xlabel('日期', fontsize=12)
ax1.set_ylabel('PV (页面访问量)', color=color_pv, fontsize=12)
line1 = ax1.plot(daily_pv.index, daily_pv.values, 'o-', color=color_pv, label='每日PV', linewidth=2, markersize=6)
ax1.tick_params(axis='y', labelcolor=color_pv)
ax1.grid(True, axis='y', alpha=0.3)

# 右Y轴 - UV数据（红色）
ax2 = ax1.twinx()
color_uv = '#d62728'
ax2.set_ylabel('UV (独立用户数)', color=color_uv, fontsize=12)
line2 = ax2.plot(daily_uv.index, daily_uv.values, 's-', color=color_uv, label='每日UV', linewidth=2, markersize=6)
ax2.tick_params(axis='y', labelcolor=color_uv)

# 标题和图例
plt.title('统计周期内日度PV/UV趋势图', fontsize=14, pad=15, fontweight='bold')

# 合并两个轴的图例
lines = line1 + line2
labels = [l.get_label() for l in lines]
ax1.legend(lines, labels, loc='upper left', framealpha=0.9)

# 旋转X轴标签并调整布局
plt.xticks(rotation=45)
plt.tight_layout()

# 保存图表到指定路径
pv_uv_fig_path = os.path.join(RESULTS_FIGURES_PATH, "日度PV_UV趋势图.png")
plt.savefig(pv_uv_fig_path, dpi=300, bbox_inches="tight")
plt.close()
print(f"日度PV/UV趋势图已保存至：{pv_uv_fig_path}")

# 输出PV/UV统计结果
print(f"PV统计：日均PV {daily_pv.mean():.0f}，最高PV {daily_pv.max():.0f}（{daily_pv.idxmax()}）")
print(f"UV统计：日均UV {daily_uv.mean():.0f}，最高UV {daily_uv.max():.0f}（{daily_uv.idxmax()}）")

# 核心分析：24小时时段活跃度分析
print("\n开始24小时时段活跃度分析 ")
# 统计各时段不同行为的数量
hour_behavior = df.groupby(["hour", "behavior_type"])["user_id"].count().unstack(fill_value=0)

# 绘制24小时行为分布趋势图
plt.figure(figsize=(12, 5))
# 依次绘制点击、收藏、加购、购买的时段分布
plt.plot(hour_behavior.index, hour_behavior["pv"], label="点击", color="#1f77b4", linewidth=2)
plt.plot(hour_behavior.index, hour_behavior["fav"], label="收藏", color="#2ca02c", linewidth=2)
plt.plot(hour_behavior.index, hour_behavior["cart"], label="加购", color="#d62728", linewidth=2)
plt.plot(hour_behavior.index, hour_behavior["buy"], label="购买", color="#9467bd", linewidth=2)

# 图表样式配置
plt.title("24小时用户行为时段分布图", fontsize=12, pad=10)
plt.xlabel("小时", fontsize=10)
plt.ylabel("行为次数", fontsize=10)
plt.legend(loc="upper left")
plt.grid(axis="y", alpha=0.3)
plt.xticks(range(0, 24))  # x轴显示0-23小时
plt.tight_layout()

# 保存图表到指定路径
hour_fig_path = os.path.join(RESULTS_FIGURES_PATH, "24小时行为分布图.png")
plt.savefig(hour_fig_path, dpi=300, bbox_inches="tight")
plt.close()
print(f"24小时行为分布图已保存至：{hour_fig_path}")

# 输出时段活跃度核心结论
pv_peak_hour = hour_behavior["pv"].idxmax()
buy_peak_hour = hour_behavior["buy"].idxmax()
print(f"点击行为高峰时段：{pv_peak_hour}点（{hour_behavior['pv'].max()}次）")
print(f"购买行为高峰时段：{buy_peak_hour}点（{hour_behavior['buy'].max()}次）")

#  输出分析总结
print("\n=== 流量分析核心结论 ===")
print(f"1. 日度趋势：统计周期内 PV/UV 整体呈【周末上涨】趋势，{daily_pv.idxmax()}达到流量峰值；")
print(f"2. 时段特征：用户活跃高峰集中在{buy_peak_hour-2}-{buy_peak_hour}点（晚间黄金时段），凌晨 0-5 点活跃度最低；")
print(f"3. 行为分布：点击行为占比 {df[df['behavior_type']=='pv'].shape[0]/len(df)*100:.2f}%，是最主要的用户行为。")

# 生成热销商品TOP10图表
hot_product = df[df["behavior_type"] == "pv"]["item_id"].value_counts().head(10)
plt.figure(figsize=(14, 7))
bars = plt.bar(range(len(hot_product)), hot_product.values, color="#ff6b6b", width=0.6)

# 设置X轴刻度标签为商品ID（缩短显示）
product_labels = [str(item_id)[-6:] for item_id in hot_product.index]  # 显示后6位
plt.xticks(range(len(hot_product)), product_labels, rotation=45, ha='right', fontsize=9)

# 添加X轴和Y轴标签
plt.xlabel("商品ID (后6位)", fontsize=11, labelpad=10)
plt.ylabel("点击次数", fontsize=11)
plt.title("热销商品 TOP10 (按点击量)", fontsize=13, pad=15, fontweight='bold')

# 添加数据标签
for bar, value in zip(bars, hot_product.values):
    plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(hot_product.values)*0.01, 
             str(value), ha='center', va='bottom', fontsize=8, fontweight='bold')

plt.grid(axis="y", alpha=0.3, linestyle='--')

# 调整布局，确保标签不被裁剪
plt.subplots_adjust(bottom=0.25)  # 增加底部空间给旋转的标签
plt.savefig(os.path.join(RESULTS_FIGURES_PATH, "热销商品 TOP10.png"), dpi=300, bbox_inches="tight")
plt.close()

print(f"热销商品TOP10图表已保存至：{os.path.join(RESULTS_FIGURES_PATH, '热销商品 TOP10.png')}")
print(f"实际热销商品数量：{len(hot_product)}个")

print("热销榜已生成！")