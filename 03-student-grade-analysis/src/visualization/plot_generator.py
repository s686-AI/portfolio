import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

# 解决中文乱码
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

def generate_all_plots(df):
    """生成所有高清图表"""
    score_cols = [col for col in df.columns if '成绩' in col]
    save_path = './plots/'

    # 1. 各科平均分柱状图
    plt.figure(figsize=(12, 6))
    means = df[score_cols].mean()
    bars = plt.bar(means.index, means.values, color='#4285F4', alpha=0.85)
    plt.title('各科目平均分对比', fontsize=15)
    plt.grid(alpha=0.3)
    for b in bars:
        plt.text(b.get_x() + b.get_width()/2, b.get_height()+1,
                 f'{b.get_height():.1f}', ha='center')
    plt.tight_layout()
    plt.savefig(save_path + '01_各科平均分柱状图.png', dpi=300)
    plt.close()

    # 2. 成绩分布箱线图
    plt.figure(figsize=(10, 5))
    sns.boxplot(data=df[score_cols], palette='Set3')
    plt.title('各科成绩分布箱线图', fontsize=15)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path + '02_各科成绩分布箱线图.png', dpi=300)
    plt.close()

    # 3. 相关性热力图
    plt.figure(figsize=(10, 8))
    sns.heatmap(df[score_cols].corr(), annot=True, cmap='coolwarm', fmt='.2f')
    plt.title('科目相关性热力图', fontsize=15)
    plt.tight_layout()
    plt.savefig(save_path + '03_科目相关性热力图.png', dpi=300)
    plt.close()

    # 4. 分数段统计（以第一科为例）
    sub = score_cols[0]
    bins = [0, 60, 75, 85, 100]
    labels = ['不及格', '及格', '良好', '优秀']
    df['分数段'] = pd.cut(df[sub], bins=bins, labels=labels)
    count = df['分数段'].value_counts()

    plt.figure(figsize=(8, 8))
    plt.pie(count, labels=count.index, autopct='%1.1f%%', colors=['#ff6b6b','#feca57','#48dbfb','#1dd1a1'])
    plt.title(f'{sub} 分数段占比', fontsize=15)
    plt.tight_layout()
    plt.savefig(save_path + f'04_{sub}分数段饼图.png', dpi=300)
    plt.close()

    # 5. 生成班级平均分对比 HTML（交互式图表）
    generate_class_comparison_html(df, score_cols, save_path)

    print("所有图表已生成完成")


def generate_class_comparison_html(df, score_cols, save_path):
    """生成班级平均分对比的 HTML 文件"""
    html_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>班级平均分对比</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body {{ font-family: Arial, sans-serif; padding: 20px; background: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 40px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        h1 {{ text-align: center; color: #333; font-size: 32px; margin-bottom: 30px; }}
        .chart-container {{ position: relative; height: 600px; width: 100%; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>班级平均分对比</h1>
        <div class="chart-container">
            <canvas id="myChart"></canvas>
        </div>
    </div>
    <script>
        const ctx = document.getElementById('myChart');
        new Chart(ctx, {{
            type: 'bar',
            data: {{
                labels: {score_cols},
                datasets: [{{
                    label: '平均分',
                    data: {[float(round(df[col].mean(), 2)) for col in score_cols]},
                    backgroundColor: [
                        'rgba(255, 99, 132, 0.8)',
                        'rgba(54, 162, 235, 0.8)',
                        'rgba(255, 206, 86, 0.8)',
                        'rgba(75, 192, 192, 0.8)',
                        'rgba(153, 102, 255, 0.8)'
                    ],
                    borderColor: [
                        'rgba(255, 99, 132, 1)',
                        'rgba(54, 162, 235, 1)',
                        'rgba(255, 206, 86, 1)',
                        'rgba(75, 192, 192, 1)',
                        'rgba(153, 102, 255, 1)'
                    ],
                    borderWidth: 2,
                    barThickness: 60,
                    maxBarThickness: 80
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{
                    legend: {{ 
                        display: true, 
                        position: 'top',
                        labels: {{
                            font: {{
                                size: 16
                            }}
                        }}
                    }},
                    title: {{ 
                        display: true, 
                        text: '各科目平均分对比',
                        font: {{
                            size: 20
                        }}
                    }},
                    tooltip: {{
                        titleFont: {{ size: 16 }},
                        bodyFont: {{ size: 14 }}
                    }}
                }},
                scales: {{
                    y: {{
                        beginAtZero: true,
                        max: 100,
                        ticks: {{
                            font: {{
                                size: 14
                            }},
                            stepSize: 10
                        }},
                        title: {{
                            display: true,
                            text: '分数',
                            font: {{
                                size: 16
                            }}
                        }}
                    }},
                    x: {{
                        ticks: {{
                            font: {{
                                size: 14
                            }}
                        }},
                        title: {{
                            display: true,
                            text: '科目',
                            font: {{
                                size: 16
                            }}
                        }}
                    }}
                }}
            }}
        }});
    </script>
</body>
</html>"""
    
    html_path = save_path + '班级平均分对比.html'
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f" HTML 交互图表已保存：{html_path}")

