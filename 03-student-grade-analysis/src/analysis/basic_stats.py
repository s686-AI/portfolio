import pandas as pd

def calculate_basic_stats(df):
    score_cols = [col for col in df.columns if '成绩' in col]
    stats = {}

    for col in score_cols:
        stats[col] = {
            '平均分': round(df[col].mean(), 2),
            '最高分': int(df[col].max()),
            '最低分': int(df[col].min()),
            '及格率%': round((df[col] >= 60).sum() / len(df) * 100, 2),
            '优秀率%': round((df[col] >= 85).sum() / len(df) * 100, 2)
        }

    # 打印结果
    for subject, res in stats.items():
        print(f"\n {subject} 统计：{res}")

    return stats

def add_total_score(df):
    score_cols = [col for col in df.columns if '成绩' in col]
    df['总分'] = df[score_cols].sum(axis=1).round(2)
    df['班级排名'] = df.groupby('班级')['总分'].rank(ascending=False, method='min')
    df['班级排名'] = df['班级排名'].astype(int)
    return df

def export_analysis_report(df, stats):
    with pd.ExcelWriter('./report/成绩分析报告.xlsx') as writer:
        df.to_excel(writer, sheet_name='学生成绩数据', index=False)
        pd.DataFrame(stats).T.to_excel(writer, sheet_name='各科统计结果')