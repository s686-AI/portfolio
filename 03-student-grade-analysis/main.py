import os
import glob
from src.data_process.load_data import load_and_clean_data
from src.analysis.basic_stats import calculate_basic_stats, add_total_score, export_analysis_report
from src.visualization.plot_generator import generate_all_plots

# 自动创建必要文件夹
os.makedirs('./data', exist_ok=True)
os.makedirs('./plots', exist_ok=True)
os.makedirs('./report', exist_ok=True)

def clear_old_plots():
    """清除旧的图表文件"""
    plot_files = glob.glob('./plots/*.png')
    for file in plot_files:
        try:
            os.remove(file)
            print(f"已删除旧图表：{os.path.basename(file)}")
        except Exception as e:
            print(f"删除失败 {os.path.basename(file)}: {e}")
    
    if plot_files:
        print(f" 共清理 {len(plot_files)} 个旧图表文件\n")

if __name__ == '__main__':
    print("=" * 50)
    print(" 学生成绩数据分析与可视化系统 启动")
    print("=" * 50)

    # 数据文件路径
    data_file_path = './data/学生成绩表.csv'

    # 1. 加载并清洗数据
    df = load_and_clean_data(data_file_path)
    if df is None:
        exit(" 数据加载失败，程序终止！")

    # 2. 计算总分 + 排名
    df = add_total_score(df)

    # 3. 基础统计分析
    stats = calculate_basic_stats(df)

    # 4. 清理旧的图表文件（在生成新图表之前清理）
    print("\n清理旧的图表文件...")
    clear_old_plots()
    
    # 5. 生成所有可视化图表
    print("开始生成新图表...")
    generate_all_plots(df)

    # 6. 导出分析报告到 Excel
    export_analysis_report(df, stats)

    print("\n 分析全部完成！")
    print(" 图表已保存至：plots 文件夹")
    print(" 分析报告已保存至：report 文件夹")

    # 自动打开图表目录
    try:
        os.startfile('./plots')
    except:
        pass