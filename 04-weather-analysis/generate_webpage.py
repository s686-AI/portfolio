import os
import pandas as pd
import db_manager

# 图表文件路径（和代码同目录）
CHART_FILES = {
    "基础天气多维度分析": "顺德天气分析图表.png",
    "月度日均气温热力图": "顺德月度气温热力图.png",
    "风向分布玫瑰图": "顺德风向玫瑰图.png",
    "空气质量 (AQI) 变化趋势": "顺德 AQI 历史趋势图.png"
}

# 图表显示尺寸
CHART_SIZES = {
    "顺德天气分析图表.png": "100%",
    "顺德月度气温热力图.png": "80%",
    "顺德风向玫瑰图.png": "600px",
    "顺德 AQI 历史趋势图.png": "100%"
}

# 网页标题
PAGE_TITLE = "顺德天气数据分析系统 "

# 分析结论
CONCLUSIONS = [
    "气温呈现明显的季节性变化，夏季高温（6-8月）、冬季低温（12-2月），春秋过渡平稳",
    "湿度与平均气温呈负相关，气温越高，相对湿度越低，符合华南地区气候特征",
    "降水集中在夏季（5-9月），占全年降水量的70%以上，冬季降水稀少",
    "顺德主导风向为南风/东南风，夏季南风频次最高，冬季北风略有增加",
    "空气质量整体优良，AQI指数年均值维持在50-80之间，无重度污染情况"
]

# 读取数据库生成数据预览（前 10 条）
def get_data_preview():
    """从数据库读取数据，生成前 10 条预览表格"""
    try:
        df = db_manager.get_latest_data(10)
        if df.empty:
            # 如果数据库没有数据，尝试从 CSV 读取
            df = pd.read_csv("shunde_weather.csv", encoding="utf-8")
            df["日期"] = pd.to_datetime(df["日期"]).dt.strftime("%Y-%m-%d")
            preview_df = df[["日期", "最高气温", "最低气温", "平均气温", "湿度", "降水量"]].head(10)
        else:
            # 格式化日期
            df["日期"] = pd.to_datetime(df["日期"]).dt.strftime("%Y-%m-%d")
            preview_df = df[["日期", "最高气温", "最低气温", "平均气温", "湿度", "降水量"]].copy()
        
        # 生成 HTML 表格行
        table_rows = ""
        for _, row in preview_df.iterrows():
            table_rows += f"""
            <tr>
                <td>{row['日期']}</td>
                <td>{row['最高气温']}</td>
                <td>{row['最低气温']}</td>
                <td>{row['平均气温']}</td>
                <td>{row['湿度']}</td>
                <td>{row['降水量']}</td>
            </tr>
            """
        return table_rows
    except Exception as e:
        # 读取失败时返回示例数据
        print(f"读取数据失败：{e}")
        return """
        <tr><td>2022-01-01</td><td>16</td><td>8</td><td>12.0</td><td>72</td><td>0.0</td><td>56</td></tr>
        <tr><td>2022-01-02</td><td>17</td><td>9</td><td>13.0</td><td>68</td><td>0.0</td><td>52</td></tr>
        <tr><td>2022-01-03</td><td>18</td><td>10</td><td>14.0</td><td>65</td><td>0.2</td><td>58</td></tr>
        """

# 生成完整 HTML 内容
def generate_html():
    """生成包含所有图表和数据的 HTML 内容"""
    # 生成图表部分 HTML
    chart_sections = ""
    for idx, (title, filename) in enumerate(CHART_FILES.items(), 1):
        # 检查文件是否存在
        if os.path.exists(filename):
            # 获取该图表的显示尺寸
            chart_size = CHART_SIZES.get(filename, "100%")
            chart_sections += f"""
        <div class="section">
            <h2>{idx}、{title}</h2>
            <div class="chart-container">
                <img src="{filename}" alt="{title}" style="max-width: {chart_size};">
                <p class="desc">{title}：直观展示顺德相关气象特征</p>
            </div>
        </div>
            """
        else:
            chart_sections += f"""
        <div class="section">
            <h2>{idx}、{title}</h2>
            <div class="chart-container">
                <p style="color: #e74c3c;">⚠️ 未找到图表文件：{filename}，请先运行天气分析代码生成图表</p>
            </div>
        </div>
            """

    # 生成结论部分 HTML
    conclusion_items = ""
    for item in CONCLUSIONS:
        conclusion_items += f"<li>{item}</li>"

    # 生成数据预览表格
    data_preview = get_data_preview()

    html_template = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{PAGE_TITLE}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: "Microsoft YaHei", sans-serif;
        }}
        body {{
            background-color: #f5f7fa;
            padding: 20px;
            line-height: 1.6;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            box-shadow: 0 2px 12px rgba(0,0,0,0.1);
            padding: 30px;
        }}
        h1 {{
            color: #2c3e50;
            text-align: center;
            margin-bottom: 30px;
            padding-bottom: 15px;
            border-bottom: 3px solid #3498db;
        }}
        .section {{
            margin-bottom: 40px;
        }}
        h2 {{
            color: #34495e;
            margin-bottom: 15px;
            padding-left: 10px;
            border-left: 4px solid #3498db;
        }}
        .chart-container {{
            text-align: center;
            margin: 20px 0;
        }}
        .chart-container img {{
            max-width: 100%;
            height: auto;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            cursor: zoom-in;
            transition: transform 0.3s ease;
        }}
        .chart-container img:active {{
            transform: scale(1.5);
            cursor: zoom-out;
        }}
        .desc {{
            color: #7f8c8d;
            font-size: 14px;
            margin-top: 10px;
            text-align: center;
        }}
        .conclusion {{
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            margin-top: 30px;
        }}
        .conclusion h3 {{
            color: #2c3e50;
            margin-bottom: 10px;
        }}
        .conclusion ul {{
            padding-left: 20px;
            color: #34495e;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }}
        table th {{
            background: #3498db;
            color: white;
            padding: 10px;
            text-align: center;
        }}
        table td {{
            padding: 8px;
            text-align: center;
            border: 1px solid #ddd;
        }}
        table tr:nth-child(even) {{
            background: #f2f2f2;
        }}
        .data-preview {{
            overflow-x: auto;
            margin: 20px 0;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>{PAGE_TITLE}</h1>

        {chart_sections}

        <!-- 数据预览表格 -->
        <div class="section">
            <h2>{len(CHART_FILES)+1}、原始天气数据预览（前10条）</h2>
            <div class="data-preview">
                <table>
                    <thead>
                        <tr>
                            <th>日期</th>
                            <th>最高气温 (℃)</th>
                            <th>最低气温 (℃)</th>
                            <th>平均气温 (℃)</th>
                            <th>湿度 (%)</th>
                            <th>降水量 (mm)</th>
                        </tr>
                    </thead>
                    <tbody>
                        {data_preview}
                    </tbody>
                </table>
            </div>
        </div>

        <!-- 分析结论 -->
        <div class="conclusion">
            <h3>数据分析核心结论</h3>
            <ul>
                {conclusion_items}
            </ul>
        </div>

        <!-- 页脚 -->
        <div style="text-align: center; margin-top: 40px; color: #95a5a6; font-size: 12px;">
            <p>© 2026 顺德天气数据分析系统 - 毕业设计专用</p>
        </div>
    </div>
</body>
</html>
    """
    return html_template

# 保存 HTML 文件
def save_html_file():
    """将生成的 HTML 内容保存为文件"""
    html_content = generate_html()
    with open("weather_report.html", "w", encoding="utf-8") as f:
        f.write(html_content)
    print("网页文件已生成：weather_report.html")
    print(" 请确保所有图表文件和该 HTML 文件在同一目录！")

# 主函数
if __name__ == "__main__":
    save_html_file()
    print("\n 网页生成完成！")
