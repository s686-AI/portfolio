# -*- coding: utf-8 -*-
"""
主运行脚本 - 按顺序执行天气分析、数据库存储和网页生成
"""

import sys
import os
import runpy

def main():
    """主函数：按顺序执行天气分析、数据库存储和网页生成"""
    print("开始执行天气数据分析与网页生成流程")
    
    # 第一步：运行天气分析
    print("运行天气数据分析...")
    try:
        runpy.run_path('weather_analysis.py', run_name='__main__')
        print("天气数据分析完成！")
    except Exception as e:
        print(f"天气数据分析失败：{e}")
        print("程序终止！")
        sys.exit(1)
    
    # 第二步：验证数据库数据
    print("\n验证数据库数据")
    try:
        import db_manager
        count = db_manager.get_data_count()
        print(f"✓ 数据库验证成功！当前记录数：{count} 条")
        
        # 显示最近的数据
        latest_data = db_manager.get_latest_data(3)
        if not latest_data.empty:
            print(f"最近 3 天数据预览：")
            for idx, row in latest_data.iterrows():
                print(f"  {row['日期']}: {row['最低气温']}~{row['最高气温']}°C")
    except Exception as e:
        print(f"数据库验证失败：{e}")
        print("程序继续执行")
    
    # 第三步：生成网页
    print("\n生成天气数据网页...")
    try:
        runpy.run_path('generate_webpage.py', run_name='__main__')
        print("网页生成完成！")
    except Exception as e:
        print(f"网页生成失败：{e}")
        print("程序终止！")
        sys.exit(1)
    
    # 完成
    print("\n所有任务执行完成！")
    print("\n生成的图表文件：")
    print("   顺德天气分析图表.png - 气温和降水趋势图")
    print("   顺德月度气温热力图.png - 月度气温热力分布")
    print("   顺德风向玫瑰图.png - 风向频率统计")
    print("   顺德 AQI 历史趋势图.png - 空气质量变化趋势")
    print("\n生成的数据文件：")
    print("   顺德天气数据.csv - CSV 格式备份")
    print("   weather.db - SQLite 数据库（主要存储）")
    print("\n生成的网页文件：")
    print("   weather_report.html - 天气数据可视化网页")

if __name__ == "__main__":
    main()
