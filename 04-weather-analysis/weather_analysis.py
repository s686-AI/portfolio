import requests
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import db_manager
import os

API_KEY = "935fa5076cfb32a1b7a351cd0592e8f6"
LOCATION_ID = "101280800"
CITY_NAME = "Shunde"
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 100
plt.rcParams['figure.figsize'] = (12, 6)

# 风向角度转换为方向
def get_wind_direction_from_deg(deg):
    """将风向角度（0-360 度）转换为风向文字"""
    if deg is None:
        return "未知"
    
    directions = ["北", "东北", "东", "东南", "南", "西南", "西", "西北"]
    # 将角度转换为索引（每个方向 45 度）
    index = int((deg + 22.5) / 45) % 8
    return directions[index]


# 读取3年历史CSV数据
def load_history_aqi_data():
    """读取2022-2024年历史空气质量数据（从CSV文件）"""
    try:
        # 读取 CSV（确保 shunde_weather.csv 和代码同路径）
        df = pd.read_csv("shunde_weather.csv", encoding="utf-8")
        # 数据清洗
        df["日期"] = pd.to_datetime(df["日期"])
        df["AQI"] = pd.to_numeric(df["AQI"], errors="coerce").fillna(0)
        # 只保留核心字段：日期、AQI
        history_df = df[["日期", "AQI"]].copy()
        # 按日期排序
        history_df = history_df.sort_values("日期").reset_index(drop=True)
        print(f"\n成功读取历史 AQI 数据：{len(history_df)}条（2022-2024）")
        return history_df
    except FileNotFoundError:
        print("\n未找到 shunde_weather.csv，跳过 AQI 趋势图！")
        return None
    except Exception as e:
        print(f"\n读取历史 AQI 数据失败：{e}，跳过 AQI 趋势图！")
        return None


# 绘制历史 AQI 趋势图
def plot_aqi_trend():
    """绘制历史空气质量趋势图（仅从 CSV 文件读取）"""
    # 读取历史数据
    history_df = load_history_aqi_data()

    if history_df is None or history_df.empty:
        print("\n 无历史 AQI 数据，跳过 AQI 趋势图生成！")
        return

    # 绘制趋势图
    plt.figure(figsize=(14, 7))

    # 绘制历史数据
    plt.plot(history_df["日期"], history_df["AQI"],
             color="#4ECDC4", linewidth=1.5, label="历史 AQI 数据", alpha=0.8)

    # 添加 AQI 等级参考线
    plt.axhline(y=50, color="green", linestyle="--", alpha=0.7, label="优（AQI≤50）")
    plt.axhline(y=100, color="yellow", linestyle="--", alpha=0.7, label="良（50<AQI≤100）")
    plt.axhline(y=150, color="orange", linestyle="--", alpha=0.7, label="轻度污染（100<AQI≤150）")

    # 图表美化
    plt.title("顺德历史空气质量 (AQI) 趋势图", fontsize=14)
    plt.xlabel("日期", fontsize=12)
    plt.ylabel("AQI 指数（越低越好）", fontsize=12)
    plt.legend(loc="upper right")
    plt.grid(alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()

    # 保存图片
    plt.savefig("顺德 AQI 历史趋势图.png", dpi=300, bbox_inches="tight")
    plt.show()
    print("\n AQI 历史趋势图生成完成！")


# API 天气数据获取
def get_weather_data_from_api():
    """使用 OpenWeatherMap 获取 6 天天气预报（每 3 小时）"""
    # 6 天预报 API
    base_url = "https://api.openweathermap.org/data/2.5/forecast"
    params = {
        "q": CITY_NAME,
        "appid": API_KEY,
        "units": "metric",  # 摄氏度
        "lang": "zh_cn"  # 中文
    }
    print(" OpenWeatherMap 6 天预报 ")
    print(f"城市：{CITY_NAME}")
    print(f"API Key: {API_KEY[:8]}...{API_KEY[-4:]}")
    try:
        response = requests.get(base_url, params=params, timeout=30)
        # 处理 401 错误（API Key 无效）
        if response.status_code == 401:
            print(f"\nAPI 认证失败 (401):")
            print(f"   原因：API Key 无效或未激活")
            print(f"\n 解决方法:")
            print(f"    访问 https://home.openweathermap.org/api_keys")
            print(f"    替换代码中的 API_KEY")
            print(f"    新 Key 可能需要 10-30 分钟激活")
            print(f"\n程序终止...")
            return None
        response.raise_for_status()
        data = response.json()
        # 提取预报数据
        weather_list = []
        for item in data.get("list", []):
            dt_txt = item.get("dt_txt", "")
            # 获取风向（使用风向角度转换为方向）
            wind_deg = item.get("wind", {}).get("deg", 0)
            wind_direction = get_wind_direction_from_deg(wind_deg)
            
            weather_dict = {
                "日期": dt_txt,
                "最高气温": float(item.get("main", {}).get("temp_max", 0)),
                "最低气温": float(item.get("main", {}).get("temp_min", 0)),
                "平均气温": float(item.get("main", {}).get("temp", 0)),
                "湿度": float(item.get("main", {}).get("humidity", 0)),
                "降水量": float(item.get("rain", {}).get("3h", 0)),
                "风速": float(item.get("wind", {}).get("speed", 0)),
                "风向": wind_direction
            }
            weather_list.append(weather_dict)

        # 转换为 DataFrame
        df = pd.DataFrame(weather_list)
        df["日期"] = pd.to_datetime(df["日期"])

        # 按天聚合（取每天的平均值）
        df_daily = df.groupby(df["日期"].dt.date).agg({
            "最高气温": "max",
            "最低气温": "min",
            "平均气温": "mean",
            "湿度": "mean",
            "降水量": "sum",
            "风速": "mean",
            "风向": lambda x: x.mode().iloc[0] if not x.mode().empty else "未知"
        }).reset_index()

        df_daily["日期"] = pd.to_datetime(df_daily["日期"])
        df_daily = df_daily.head(6)  # 只取前 6 天

        # 数值列清洗
        numeric_cols = ["最高气温", "最低气温", "平均气温", "湿度", "降水量", "风速"]
        for col in numeric_cols:
            df_daily[col] = pd.to_numeric(df_daily[col], errors="coerce").fillna(0)

        # 气温日较差
        df_daily["气温日较差"] = df_daily["最高气温"] - df_daily["最低气温"]

        # 从 CSV 文件中读取 AQI 数据并合并
        try:
            aqi_df = pd.read_csv("shunde_weather.csv", encoding="utf-8")
            aqi_df["日期"] = pd.to_datetime(aqi_df["日期"])
            aqi_df = aqi_df[["日期", "AQI"]]
            
            # 合并 AQI 数据
            df_daily = df_daily.merge(aqi_df, on="日期", how="left")
            # 填充缺失的 AQI 值（未来预报没有 AQI 数据）
            df_daily["AQI"] = df_daily["AQI"].fillna(0).astype(int)
            print(f" 已合并 AQI 数据")
        except Exception as e:
            print(f" 无法读取 AQI 数据：{e}")
            df_daily["AQI"] = 0

        print(f"\n成功获取 {len(df_daily)} 天天气数据！")
        print(f"   城市：{data.get('city', {}).get('name', 'Unknown')}")
        print(f"   国家：{data.get('city', {}).get('country', 'Unknown')}")
        
        # 打印每天详细温度数据
        print(f"\n详细温度数据：")
        for idx, row in df_daily.iterrows():
            date_str = row['日期'].strftime('%Y-%m-%d')
            print(f"  {date_str}: 最高{row['最高气温']:.1f}℃ | 最低{row['最低气温']:.1f}℃ | 平均{row['平均气温']:.1f}℃ | AQI: {row['AQI']}")
        
        return df_daily

    except requests.exceptions.Timeout:
        print("请求超时！")
        return None
    except requests.exceptions.RequestException as e:
        print(f"网络异常：{e}")
        return None
    except Exception as e:
        print(f" 数据解析失败：{e}")
        return None


# 基础可视化
def plot_weather_analysis(df):
    if df is None or df.empty:
        print("无数据可可视化！")
        return

    # 读取shunde.csv历史数据用于箱线图分析
    try:
        historical_df = pd.read_csv("shunde.csv", encoding="utf-8-sig")
        historical_df["日期"] = pd.to_datetime(historical_df["日期"])
        
        # 处理数值列
        historical_df["最高气温"] = pd.to_numeric(historical_df["最高气温"], errors="coerce")
        historical_df["最低气温"] = pd.to_numeric(historical_df["最低气温"], errors="coerce")
        historical_df["气温日较差"] = historical_df["最高气温"] - historical_df["最低气温"]
        historical_df = historical_df.dropna(subset=["气温日较差"])
        
        print(f"已加载shunde.csv历史数据 {len(historical_df)} 条用于箱线图分析")
        
        # 如果也有当前API数据，将其加入箱线图数据中
        df_copy = df.copy()
        df_copy["气温日较差"] = df_copy["最高气温"] - df_copy["最低气温"]
        
        # 合并shunde.csv历史数据和当前API获取的6天预报数据
        combined_df = pd.concat([historical_df[["气温日较差"]], df_copy[["气温日较差"]]], ignore_index=True)
        
        print(f"合并后用于箱线图的数据总计 {len(combined_df)} 条")
        
    except Exception as e:
        print(f"无法加载shunde.csv历史数据：{e}")
        # 如果无法加载历史数据，则仅使用当前API数据
        df_copy = df.copy()
        df_copy["气温日较差"] = df_copy["最高气温"] - df_copy["最低气温"]
        combined_df = df_copy[["气温日较差"]]
        print("仅使用当前API获取的6天数据进行箱线图分析")

    # 气温趋势、湿度相关性、降水量、气温日较差
    plt.subplot(2, 2, 1)
    plt.plot(df["日期"], df["最高气温"], label="最高气温", color="#FF6B6B", linewidth=2)
    plt.plot(df["日期"], df["最低气温"], label="最低气温", color="#4ECDC4", linewidth=2)
    plt.plot(df["日期"], df["平均气温"], label="平均气温", color="#45B7D1", linewidth=1.5, linestyle="--")
    plt.title("顺德气温时间变化趋势", fontsize=12)
    plt.xlabel("日期")
    plt.ylabel("气温（℃）")
    plt.grid(alpha=0.3)
    plt.legend()
    plt.xticks(rotation=45)

    plt.subplot(2, 2, 2)
    sns.scatterplot(x="平均气温", y="湿度", data=df, color="#96CEB4", alpha=0.7)
    sns.regplot(x="平均气温", y="湿度", data=df, scatter=False, color="#FF8C42", line_kws={'linewidth': 1})
    plt.title("湿度与平均气温相关性", fontsize=12)
    plt.xlabel("平均气温（℃）")
    plt.ylabel("湿度（%）")
    plt.grid(alpha=0.3)

    plt.subplot(2, 2, 3)
    rain_df = df[df["降水量"] > 0]
    plt.bar(rain_df["日期"], rain_df["降水量"], color="#6C5CE7", alpha=0.8)
    plt.title("降水量分布（仅显示有降水日期）", fontsize=12)
    plt.xlabel("日期")
    plt.ylabel("降水量（mm）")
    plt.grid(alpha=0.3)
    plt.xticks(rotation=45)

    plt.subplot(2, 2, 4)
    if combined_df is not None and len(combined_df) > 0:
        # 使用matplotlib绘制自定义样式的箱线图
        box = plt.boxplot(
            combined_df["气温日较差"],
            vert=True,
            patch_artist=True,
            showfliers=False,
            widths=0.5
        )
        
        # 设置箱体样式：浅蓝色填充，蓝色边框
        for patch in box['boxes']:
            patch.set_facecolor('#ADD8E6')
            patch.set_edgecolor('#0000FF')
            patch.set_linewidth(2)
        
        # 设置中位数线为红色
        for median in box['medians']:
            median.set_color('#FF0000')
            median.set_linewidth(2)
        
        # 设置须线样式
        for whisker in box['whiskers']:
            whisker.set_color('#0000FF')
            whisker.set_linewidth(1.5)
        
        # 设置帽线样式
        for cap in box['caps']:
            cap.set_color('#0000FF')
            cap.set_linewidth(1.5)
        
        # 添加统计信息标注
        q1 = combined_df["气温日较差"].quantile(0.25)
        median = combined_df["气温日较差"].median()
        q3 = combined_df["气温日较差"].quantile(0.75)
        min_val = combined_df["气温日较差"].min()
        max_val = combined_df["气温日较差"].max()
        
        plt.axhline(y=q1, color='blue', linestyle='--', alpha=0.5, label=f'下四分位数(Q1): {q1:.1f}℃')
        plt.axhline(y=median, color='red', linestyle='--', alpha=0.5, label=f'中位数: {median:.1f}℃')
        plt.axhline(y=q3, color='green', linestyle='--', alpha=0.5, label=f'上四分位数(Q3): {q3:.1f}℃')
        plt.legend(fontsize=8)
        
        print(f"\n气温日较差统计信息（shunde.csv历史数据和6天预报数据结合）：")
        print(f"  总数据量: {len(combined_df)} 条")
        print(f"  最小值: {min_val:.1f}℃")
        print(f"  下四分位数(Q1): {q1:.1f}℃")
        print(f"  中位数: {median:.1f}℃")
        print(f"  上四分位数(Q3): {q3:.1f}℃")
        print(f"  最大值: {max_val:.1f}℃")
    else:
        # 如果没有合并数据，使用默认样式
        box = plt.boxplot(
            df["气温日较差"],
            vert=True,
            patch_artist=True,
            showfliers=False,
            widths=0.5
        )
        for patch in box['boxes']:
            patch.set_facecolor('#ADD8E6')
            patch.set_edgecolor('#0000FF')
            patch.set_linewidth(2)
        for median in box['medians']:
            median.set_color('#FF0000')
            median.set_linewidth(2)
    
    plt.title("顺德地区气温日较差箱线图(2025-2026)", fontsize=12)
    plt.ylabel("气温日较差（℃）")
    plt.xticks([1], ['气温日较差'])
    plt.grid(True, alpha=0.3, linestyle='--', axis='y')

    plt.tight_layout()
    plt.savefig("顺德天气分析图表.png", dpi=300, bbox_inches="tight")
    plt.show()

    # 月度热力图（使用shunde.csv历史数据）
    try:
        heatmap_df = pd.read_csv("shunde.csv", encoding="utf-8-sig")
        heatmap_df["日期"] = pd.to_datetime(heatmap_df["日期"])
        heatmap_df["平均气温"] = pd.to_numeric(heatmap_df["平均气温"], errors="coerce")
        
        # 提取月份和日期
        heatmap_df["月份"] = heatmap_df["日期"].dt.month
        heatmap_df["日"] = heatmap_df["日期"].dt.day
        
        # 创建透视表：行为日期，列为月份，值为平均气温
        pivot_df = heatmap_df.pivot_table(index="日", columns="月份", values="平均气温", aggfunc="mean")
        
        plt.figure(figsize=(12, 8))
        sns.heatmap(pivot_df, cmap="coolwarm", annot=False, fmt=".1f", linewidths=0.5)
        plt.title("顺德月度日均气温热力图（基于shunde.csv历史数据）", fontsize=14)
        plt.xlabel("月份", fontsize=12)
        plt.ylabel("日期", fontsize=12)
        plt.tight_layout()
        plt.savefig("顺德月度气温热力图.png", dpi=300, bbox_inches="tight")
        plt.show()
        print(f"月度热力图生成完成！使用 {len(heatmap_df)} 条历史数据")
    except Exception as e:
        print(f"生成月度热力图失败：{e}")
        # 降级方案：使用API数据
        df["月份"] = df["日期"].dt.month
        df["日"] = df["日期"].dt.day
        pivot_df = df.pivot_table(index="日", columns="月份", values="平均气温", aggfunc="mean")
        plt.figure(figsize=(10, 8))
        sns.heatmap(pivot_df, cmap="coolwarm", annot=False, fmt=".1f")
        plt.title("顺德月度日均气温热力图", fontsize=14)
        plt.xlabel("月份")
        plt.ylabel("日期")
        plt.tight_layout()
        plt.savefig("顺德月度气温热力图.png", dpi=300)
        plt.show()

    df.to_csv("顺德天气数据.csv", index=False, encoding="utf-8")
    
    # 同时保存到 SQLite 数据库
    db_manager.init_database()
    
    # 先导入 shunde.csv 历史数据到数据库
    print("\n正在导入 shunde.csv 历史数据到数据库...")
    db_manager.import_csv_to_database("shunde.csv")
    
    # 再插入 API 获取的6天数据（会更新或新增）
    db_manager.insert_weather_data(df)
    
    # 从数据库导出合并后的完整数据，覆盖 shunde.csv
    print("\n正在更新 shunde.csv 文件...")
    all_data = db_manager.get_all_data()
    if not all_data.empty:
        # 只保留 shunde.csv 原有的列
        columns_to_keep = ['日期', '最高气温', '最低气温', '平均气温', '天气状况', '风向', '风力等级', '日照时长']
        
        # 如果数据库中有这些列，就保留；否则使用现有列
        available_columns = [col for col in columns_to_keep if col in all_data.columns]
        if available_columns:
            export_df = all_data[available_columns]
        else:
            export_df = all_data
        
        # 按日期排序
        export_df = export_df.sort_values('日期').reset_index(drop=True)
        
        # 覆盖保存 shunde.csv
        export_df.to_csv("shunde.csv", index=False, encoding="utf-8-sig")
        print(f"shunde.csv 已更新！当前共 {len(export_df)} 条记录")
    else:
        print("警告：数据库中没有数据，shunde.csv 未更新")
    
    # 也导出一个带时间戳的备份文件
    from datetime import datetime
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_filename = f"shunde_backup_{timestamp}.csv"
    all_data.to_csv(backup_filename, index=False, encoding="utf-8-sig")
    print(f"备份文件已保存：{backup_filename}")
    
    print("基础分析完成，数据已保存到数据库和 shunde.csv！")


# 风向玫瑰图
def plot_wind_rose(df):
    """绘制顺德风向玫瑰图（使用shunde.csv历史数据）"""
    # 读取shunde.csv历史数据
    try:
        wind_df = pd.read_csv("shunde.csv", encoding="utf-8-sig")
        print(f"已加载shunde.csv风向数据 {len(wind_df)} 条")
    except Exception as e:
        print(f"无法加载shunde.csv，使用API数据：{e}")
        wind_df = df.copy()
    
    if wind_df is None or wind_df.empty:
        print("无风向数据可可视化！")
        return
    
    # 检查是否有风向列
    if "风向" not in wind_df.columns:
        print("shunde.csv中没有风向数据，使用API数据")
        wind_df = df.copy()
    
    # 简化风向分类
    wind_dir_map = {
        "东": "E", "南": "S", "西": "W", "北": "N",
        "东北": "NE", "东南": "SE", "西北": "NW", "西南": "SW",
        "东风": "E", "南风": "S", "西风": "W", "北风": "N",
        "东北风": "NE", "东南风": "SE", "西北风": "NW", "西南风": "SW"
    }
    wind_df["风向简化"] = wind_df["风向"].map(lambda x: wind_dir_map.get(str(x).strip(), "其他"))
    
    # 统计各风向频次
    dir_count = wind_df["风向简化"].value_counts()
    
    # 绘制极坐标玫瑰图
    plt.figure(figsize=(8, 8))
    ax = plt.subplot(projection="polar")
    angles = np.linspace(0, 2 * np.pi, len(dir_count), endpoint=False)
    bars = ax.bar(angles, dir_count.values, width=0.5, color="#74B9FF", alpha=0.8, edgecolor='#0000FF', linewidth=1.5)
    
    # 设置角度标签
    ax.set_xticks(angles)
    ax.set_xticklabels(dir_count.index, fontsize=10)
    ax.set_ylim(0, max(dir_count.values) * 1.2)
    
    # 添加数值标签
    for i, (angle, value) in enumerate(zip(angles, dir_count.values)):
        ax.text(angle, value + max(dir_count.values) * 0.05, str(value), 
                ha='center', va='bottom', fontsize=9)
    
    plt.title(f"顺德风向分布玫瑰图（基于shunde.csv，共{len(wind_df)}天）", fontsize=14, pad=20)
    plt.savefig("顺德风向玫瑰图.png", dpi=300, bbox_inches="tight")
    plt.show()
    print(f"风向玫瑰图生成完成！")


# 批量获取多年数据
def get_yearly_weather_data(year=2024):
    """批量获取某一年的天气数据（按月分批请求）"""
    total_df = None
    for month in range(1, 13):
        # 处理每月最后一天
        if month in [1, 3, 5, 7, 8, 10, 12]:
            end_day = 31
        elif month == 2:
            end_day = 28  # 忽略闰年
        else:
            end_day = 30

        start_date = f"{year}{month:02d}01"
        end_date = f"{year}{month:02d}{end_day}"

        print(f"\n 获取{year}年{month}月数据 ")
        monthly_df = get_weather_data_from_api()

        # 合并月度数据
        if monthly_df is not None:
            if total_df is None:
                total_df = monthly_df
            else:
                total_df = pd.concat([total_df, monthly_df])

    if total_df is not None:
        total_df.to_csv(f"{year}年顺德天气数据.csv", index=False, encoding="utf-8")
        print(f"\n {year}年数据已保存为：{year}年顺德天气数据.csv")
    return total_df


def cleanup_old_backups(max_backups=2):
    """清理旧的备份文件，只保留最新的N个"""
    import glob
    
    # 查找所有备份文件
    backup_files = glob.glob("shunde_backup_*.csv")
    
    if len(backup_files) > max_backups:
        # 按文件修改时间排序
        backup_files.sort(key=os.path.getmtime)
        
        # 删除最旧的备份文件
        files_to_delete = backup_files[:-max_backups]
        for file_path in files_to_delete:
            try:
                os.remove(file_path)
                print(f"已删除旧备份：{file_path}")
            except Exception as e:
                print(f"删除备份失败：{e}")

# 主函数：整合所有功能
if __name__ == "__main__":
    print("开始调用 OpenWeatherMap 6 天预报 API ")
    
    # 1. 获取 6 天天气数据
    weather_df = get_weather_data_from_api()

    # 检查是否成功获取数据
    if weather_df is None or weather_df.empty:
        print("\n错误：未能获取天气数据，程序终止！")
        print("请检查 API Key 是否有效或网络连接是否正常")
        exit()

    print("\n开始生成基础可视化图表 ")
    # 2. 生成天气分析图表（内部会处理数据合并和保存）
    plot_weather_analysis(weather_df)
    plot_wind_rose(weather_df)

    print("\n开始生成 AQI 历史趋势图 ")
    # 3. 生成 AQI 历史趋势图（仅从 CSV 读取）
    plot_aqi_trend()

    # 4. 清理旧的备份文件
    cleanup_old_backups(max_backups=2)

    print("\n所有分析完成！生成的文件：")
    print("1. 顺德天气分析图表.png（基础天气分析）")
    print("2. 顺德月度气温热力图.png（气温热力图）")
    print("3. 顺德风向玫瑰图.png（风向分布）")
    print("4. 顺德 AQI 历史趋势图.png（空气质量趋势）")
    print("\n数据文件：")
    print("   shunde.csv - 完整数据（历史+API，自动更新）")
    print("   shunde_backup.csv - 上一次运行前的备份")
    print("   weather.db - SQLite 数据库（主要存储）")
    print("   顺德天气数据.csv - API 6天数据备份")
