# src/visualize/draw_charts.py
import os
import pandas as pd
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["SimHei"]
plt.rcParams["axes.unicode_minus"] = False

def run_visual():
    print("开始生成高清图表...")

    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    clean_path = os.path.join(BASE_DIR, "data", "clean", "clean_data.csv")
    img_path = os.path.join(BASE_DIR, "output", "images")

    df = pd.read_csv(clean_path)

    # 图表1：场所消费
    loc_data = df.groupby("location")["money"].sum().sort_values(ascending=False)
    plt.figure(figsize=(11,6))
    loc_data.plot(kind="bar", color="#5b9bd5")
    plt.title("校园各场所消费总额")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(os.path.join(img_path, "location_bar.png"), dpi=300)
    plt.close()

    # 图表2：性别饼图
    if "gender" in df.columns:
        gen_data = df.groupby("gender")["money"].sum()
        plt.figure(figsize=(6,6))
        gen_data.plot(kind="pie", autopct="%1.1f%%", colors=["#5b9bd5","#ed7d31"])
        plt.title("男女消费占比")
        plt.tight_layout()
        plt.savefig(os.path.join(img_path, "gender_pie.png"), dpi=300)
        plt.close()

    # 图表3：消费分布
    plt.figure(figsize=(10,5))
    plt.hist(df["money"], bins=30, color="#4285F4", alpha=0.7, range=(0, 2000))
    plt.title("学生单次消费金额分布")
    plt.xlabel("金额（元）")
    plt.ylabel("次数")
    plt.tight_layout()
    plt.savefig(os.path.join(img_path, "money_hist.png"), dpi=300)
    plt.close()

    # 图表4：各场所消费次数
    loc_cnt = df["location"].value_counts()
    plt.figure(figsize=(12, 6))
    bars = plt.bar(loc_cnt.index, loc_cnt.values, color="#FBBC05")
    for b in bars:
        h = b.get_height()
        plt.text(b.get_x() + b.get_width() / 2, h + 30, str(int(h)), ha="center")
    plt.title("各场所消费次数统计")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig(os.path.join(img_path, "location_count.png"), dpi=300)
    plt.close()

    #消费金额区间统计
    bins = [0, 50, 200, 500, 1000, 99999]
    labels = ["0-50", "51-200", "201-500", "501-1000", "1000以上"]
    df["range"] = pd.cut(df["money"], bins=bins, labels=labels)
    r = df["range"].value_counts().sort_index()
    plt.figure(figsize=(10, 5))
    plt.bar(r.index, r.values, color="#9C27B0")
    plt.title("消费金额区间分布")
    plt.tight_layout()
    plt.savefig(os.path.join(img_path, "money_range.png"), dpi=300)
    plt.close()

    print(" 所有图表已生成完毕！")