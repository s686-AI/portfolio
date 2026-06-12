# 校园学生消费行为分析系统

针对校园消费数据的分析系统，实现数据清洗、统计分析和可视化展示的全流程。

## 功能特性

### 数据清洗
- 电商数据映射为校园消费场景
- 去重、缺失值处理
- 异常值检测（负金额、零金额）
- 字段重命名与标准化

### 消费分析
- 各场所消费总额统计
- 男女消费对比分析
- 单次消费金额分布
- 消费金额区间统计

### 数据库存储
- SQLite数据库
- 数据表自动创建
- 批量数据导入

### 可视化展示
- 消费总额柱状图
- 性别消费饼图
- 金额分布直方图
- 消费次数统计图
- 金额区间分布图

### GUI应用
- Tkinter桌面界面
- 一键运行全流程
- 打开图表文件夹
- 打开HTML报告

## 技术栈

- **编程语言：** Python 3.x
- **数据处理：** Pandas
- **可视化：** Matplotlib
- **数据库：** SQLite
- **GUI：** Tkinter
- **Web：** HTML/CSS

## 项目结构

```
├── main.py                        # 主程序入口
├── index.html                     # HTML报告模板
├── requirements.txt               # 依赖列表
├── src/                           # 源代码
│   ├── data_process/              # 数据处理模块
│   │   └── clean_data.py          # 数据清洗
│   ├── analyze/                   # 分析模块
│   │   └── analyze_core.py        # 核心分析
│   ├── database/                  # 数据库模块
│   │   └── db_init.py             # 数据库初始化
│   ├── visualize/                 # 可视化模块
│   │   └── draw_charts.py         # 图表生成
│   └── ui/                        # GUI模块
│       └── ui.py                  # 界面设计
├── data/                          # 数据目录
│   ├── raw/                       # 原始数据
│   │   └── data_clean.csv
│   └── clean/                     # 清洗后数据
│       └── clean_data.csv
├── output/                        # 输出目录
│   ├── images/                    # 图表
│   │   ├── location_bar.png
│   │   ├── gender_pie.png
│   │   ├── money_hist.png
│   │   ├── location_count.png
│   │   └── money_range.png
│   └── reports/                   # 报告
│       └── result.csv
└── db/                            # 数据库
    └── consume.db
```

## 安装与使用

### 环境要求

- Python 3.8+
- 依赖库：pandas, matplotlib, tkinter

### 安装依赖

```bash
pip install pandas matplotlib
```

### 运行方式

#### 方式一：GUI界面
```bash
python src/ui/ui.py
```

#### 方式二：命令行
```bash
python main.py
```

### 输出结果

运行完成后，系统会：
1. 生成5张高清图表（300 DPI）
2. 创建SQLite数据库
3. 生成HTML报告
4. 自动打开图表文件夹

## 图表说明

### 1. 校园各场所消费总额
展示各消费场所（食堂、超市、图书馆等）的消费总额对比。

### 2. 男女消费占比
展示男女学生消费金额的比例分布。

### 3. 学生单次消费金额分布
展示学生单次消费金额的频率分布。

### 4. 各场所消费次数统计
展示各消费场所的消费次数对比。

### 5. 消费金额区间分布
展示消费金额在各区间（0-50、51-200等）的分布。

## 数据映射

原始电商数据通过以下映射转换为校园消费场景：

| 原始字段 | 映射后字段 | 说明 |
|---------|-----------|------|
| user_id | student_id | 学生ID |
| price | money | 消费金额 |
| category_code | location | 消费场所 |
| sex | gender | 性别 |

## 分析维度

1. **消费总额** - 各场所消费金额对比
2. **消费频次** - 各场所消费次数统计
3. **金额分布** - 单次消费金额分布特征
4. **性别差异** - 男女消费行为差异

## 扩展方向

- 增加时间维度分析
- 接入真实校园消费数据
- 添加消费预测模型
- 部署为Web应用
