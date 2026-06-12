import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os
import sys
from pyecharts import options as opts
from pyecharts.charts import Funnel

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from utils import set_chinese_font, get_data_processed_path, get_figures_path, get_html_path, get_tables_path

#  路径配置 & 自动创建文件夹
DATA_PROCESSED_PATH = get_data_processed_path()
RESULTS_FIGURES_PATH = get_figures_path()
RESULTS_HTML_PATH = get_html_path()
RESULTS_TABLES_PATH = get_tables_path()

#  读取预处理后的数据
try:
    processed_data_path = os.path.join(DATA_PROCESSED_PATH, "清洗后用户行为数据.csv")
    df = pd.read_csv(processed_data_path, encoding="utf-8-sig")
    # 转换datetime字段
    df["datetime"] = pd.to_datetime(df["datetime"])
    print(f"成功读取预处理后数据，共 {len(df)} 条记录")
except FileNotFoundError:
    print("未找到清洗后用户行为数据！请先运行03_data_preprocess.py生成数据")
    exit()

# 初始化中文显示
set_chinese_font()

#  核心：转化漏斗数据计算（基于行为次数）
print("\n=== 开始转化漏斗分析 ===")

# 4.1 统计各环节的行为次数
view_count = len(df[df['behavior_type'] == 'pv'])
fav_count = len(df[df['behavior_type'] == 'fav'])
cart_count = len(df[df['behavior_type'] == 'cart'])
purchase_count = len(df[df['behavior_type'] == 'buy'])

# 4.2 整理漏斗数据（按数值递减排序，确保漏斗形状）
# 将环节和数值打包后按数值降序排列
funnel_data = sorted(
    zip(["浏览", "收藏", "加购", "购买"], [view_count, fav_count, cart_count, purchase_count]),
    key=lambda x: x[1],
    reverse=True
)
stage_names = [item[0] for item in funnel_data]
stage_values = [item[1] for item in funnel_data]

print(f"调试 - 各环节行为次数：")
for i in range(len(stage_names)):
    print(f"  {stage_names[i]}: {stage_values[i]} 次")

# 4.4 计算各环节转化率（相对于上一环节）
conversion_rates = []
for i in range(1, len(stage_values)):
    if stage_values[i-1] == 0:
        rate = 0.0
    else:
        rate = stage_values[i] / stage_values[i-1] * 100
    conversion_rates.append(round(rate, 2))

# 4.5 计算整体转化率（购买/浏览）
overall_conversion = round(stage_values[-1] / stage_values[0] * 100, 2) if stage_values[0] != 0 else 0.0

#  生成交互式漏斗图（Pyecharts，HTML格式）
# 将数据按数值降序排列（Pyecharts 漏斗图默认从上到下是降序）
funnel_data_sorted = sorted(
    zip(stage_names, stage_values), 
    key=lambda x: x[1], 
    reverse=True
)
funnel_data = [list(item) for item in funnel_data_sorted]
print(f"调试 - 排序后的数据：{funnel_data}")

# 创建漏斗图（调整为更宽的显示比例）
funnel_chart = Funnel()
funnel_chart.add(
    series_name="转化漏斗",
    data_pair=funnel_data,
    gap=2,
    tooltip_opts=opts.TooltipOpts(trigger="item", formatter="{b}: {c}次"),
    label_opts=opts.LabelOpts(
        is_show=True, 
        position="inside", 
        formatter="{b}: {c}次"
    ),
    itemstyle_opts=opts.ItemStyleOpts(border_color="#fff", border_width=1),
    width="60%",
)
funnel_chart.set_global_opts(
    title_opts=opts.TitleOpts(title="电商用户行为转化漏斗图"),
    legend_opts=opts.LegendOpts(pos_bottom="0%", orient="horizontal"),
)

# 保存 HTML 文件
funnel_html_path = os.path.join(RESULTS_HTML_PATH, "用户行为转化漏斗.html")
funnel_chart.render(funnel_html_path)

# 修改 HTML 样式，调整布局
with open(funnel_html_path, 'r', encoding='utf-8') as f:
    html_content = f.read()

# 修改 body 样式，添加容器布局
html_content = html_content.replace(
    '<body >',
    '<body style="margin: 0; padding: 20px; font-family: sans-serif;">'
)

# 修改图表容器为居中显示（调整宽度为60%）
html_content = html_content.replace(
    'style="width:900px; height:500px; "',
    'style="width: 60%; height: 500px; float: left; "'
)

# 构建分析文本 HTML（使用 float 布局并排显示）
analysis_html = f"""
<div style="width: 38%; float: right; background: #f8f9fa; padding: 20px; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); min-height: 500px; box-sizing: border-box;">
    <h3 style="color: #333; border-bottom: 2px solid #1f77b4; padding-bottom: 10px; margin-top: 0;">用户路径转化分析</h3>
    <div style="margin-top: 15px; line-height: 1.8; color: #555;">
        <p><strong>统计维度：</strong>基于行为次数（PV/FAV/CART/BUY）</p>
        <p><strong>整体转化率：</strong>{overall_conversion}%（{purchase_count}/{view_count}次）</p>
        <p><strong>各环节转化率：</strong></p>
        <ul style="padding-left: 20px;">
"""

for i in range(1, len(stage_names)):
    analysis_html += f'<li>{stage_names[i-1]} → {stage_names[i]}：{conversion_rates[i-1]}%</li>\n'

analysis_html += f"""
        </ul>
        <p style="margin-top: 15px; color: #d62728;"><strong>瓶颈环节：</strong>{stage_names[conversion_rates.index(min(conversion_rates))]} → {stage_names[conversion_rates.index(min(conversion_rates))+1]}（{min(conversion_rates)}%）</p>
    </div>
</div>
<div style="clear: both;"></div>
"""

# 将分析文本插入到 HTML body 中
html_content = html_content.replace('</body>', f'{analysis_html}</body>')

with open(funnel_html_path, 'w', encoding='utf-8') as f:
    f.write(html_content)

print(f"交互式漏斗图已保存至：{funnel_html_path}")

# 生成静态漏斗图（Matplotlib，PNG格式）
plt.figure(figsize=(10, 6))
# 绘制漏斗柱状图（使用对数变换缩小高度差距，宽度保持一致）
x = np.arange(len(stage_names))
width = 0.5  # 固定宽度
colors = ["#1f77b4", "#2ca02c", "#ff7f0e", "#d62728"]

# 使用对数变换缩小高度差异（避免浏览柱太高，其他柱太小）
stage_values_display = [np.log10(v) for v in stage_values]
# 缩放到合适范围
max_val = max(stage_values_display)
stage_values_display = [v / max_val * 70 + 10 for v in stage_values_display]  # 范围10-80

# 绘制漏斗柱
bars = plt.bar(
    x, stage_values_display, width=width, color=colors, alpha=0.8, edgecolor="white", linewidth=2
)

# 添加数值标签和转化率标签
for i, (bar, value, original_value) in enumerate(zip(bars, stage_values_display, stage_values)):
    # 数值标签（柱子上方）
    plt.text(
        bar.get_x() + bar.get_width()/2, bar.get_height() + 3,
        f"{original_value} 次", ha="center", va="bottom", fontsize=10, fontweight='bold'
    )
    
    # 转化率标签（柱子内部）
    if i > 0:
        plt.text(
            bar.get_x() + bar.get_width()/2, bar.get_height() * 0.5,
            f'{conversion_rates[i-1]}%',
            ha="center", va="center",
            fontsize=11,
            fontweight='bold',
            color='white'
        )
    
    # 浏览环节标注初始流量
    if i == 0:
        plt.text(
            bar.get_x() + bar.get_width()/2, value * 0.6,
            f"初始流量\n100%", ha="center", va="center",
            fontsize=11, color='#1f77b4', fontweight='bold',
            bbox=dict(boxstyle="round,pad=0.5", fc="white", ec="#1f77b4", alpha=0.9)
        )

# 图表样式配置
plt.title("电商用户行为转化漏斗图", fontsize=12, pad=20)
plt.xticks(x, stage_names, fontsize=10)
plt.ylabel("行为次数（对数变换）", fontsize=10)
plt.grid(axis="y", alpha=0.3, linestyle="--")
plt.ylim(0, 120)  # 留出顶部空间放标签
plt.yticks([])  # 隐藏Y轴刻度（因为使用了对数变换）
plt.tight_layout()

# 保存静态图
funnel_png_path = os.path.join(RESULTS_FIGURES_PATH, "用户行为转化漏斗.png")
plt.savefig(funnel_png_path, dpi=300, bbox_inches="tight")
plt.close()
print(f"静态漏斗图已保存至：{funnel_png_path}")

# 输出漏斗分析结果（保存为CSV）
funnel_result = pd.DataFrame({
    "转化环节": stage_names,
    "去重用户数": stage_values,
    "环比转化率（%）": ["-"] + [f"{rate}%" for rate in conversion_rates],
    "整体转化率（%）": [f"{overall_conversion}%" if i == len(stage_names)-1 else "-" for i in range(len(stage_names))]
})
funnel_csv_path = os.path.join(RESULTS_TABLES_PATH, "转化漏斗分析结果.csv")
funnel_result.to_csv(funnel_csv_path, index=False, encoding="utf-8-sig")
print(f"漏斗分析结果已保存至：{funnel_csv_path}")

#  输出核心结论
print("\n=== 转化漏斗核心结论 ===")
print(f"1. 各环节转化数据（基于行为次数）：")
for i in range(len(stage_names)):
    if i == 0:
        print(f"   - {stage_names[i]}：{stage_values[i]} 次（初始流量）")
    else:
        print(f"   - {stage_names[i]}：{stage_values[i]} 次（环比转化率 {conversion_rates[i-1]}%）")
print(f"2. 整体转化率：购买用户占浏览用户的 {overall_conversion}%，反映用户最终转化效率；")
print(f"3. 核心瓶颈：{'→'.join(stage_names[conversion_rates.index(min(conversion_rates)):conversion_rates.index(min(conversion_rates))+2])} 环节转化率最低（{min(conversion_rates)}%），是提升转化的关键突破点。")