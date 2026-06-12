# 电商用户行为分析系统

完整的电商数据分析系统，实现从数据采集到可视化展示的全流程。

## 功能特性

### 数据采集
- 爬取图书电商商品数据（72条）
- 生成2万条模拟用户行为数据
- 支持真实用户行为数据（76万条）

### 数据预处理
- 数据清洗：去重、缺失值处理
- 异常值检测与处理
- 数据格式标准化

### 流量分析
- 日度PV/UV趋势图
- 24小时行为分布图
- 用户活跃度分析

### 漏斗分析
- 用户行为转化漏斗
- 各环节转化率计算
- 流失用户分析

### RFM分析
- 用户价值分层（重要价值、重要发展、重要保持、重要挽留）
- 复购率统计
- 用户活跃度画像

## 技术栈

- **编程语言：** Python 3.x
- **数据处理：** Pandas, NumPy
- **可视化：** Matplotlib, Seaborn, Pyecharts
- **数据库：** SQLite
- **GUI：** Tkinter
- **Web展示：** HTML/CSS

## 项目结构

```
├── code/                           # 代码目录
│   ├── 01_data_crawl.py           # 数据爬取模块
│   ├── 02_data_simulate.py        # 数据模拟模块
│   ├── 03_data_preprocess.py      # 数据预处理模块
│   ├── 04_traffic_analysis.py     # 流量分析模块
│   ├── 05_funnel_analysis.py      # 漏斗分析模块
│   ├── 06_rfm_analysis.py         # RFM用户价值分析
│   ├── 07_web_display.py          # Web可视化展示
│   ├── gui_main.py                # 桌面GUI控制程序
│   ├── run_all.py                 # 命令行批量运行
│   └── utils.py                   # 工具函数库
├── data/                          # 数据目录
│   ├── raw/                       # 原始数据
│   └── processed/                 # 处理后数据
├── results/                       # 分析结果
│   ├── figures/                   # 可视化图表
│   ├── tables/                    # 数据表格
│   └── html/                      # 交互式图表
└── 项目结构说明.md
```

## 安装与使用

### 环境要求

- Python 3.8+
- 依赖库：pandas, matplotlib, seaborn, pyecharts, tkinter

### 安装依赖

```bash
pip install pandas matplotlib seaborn pyecharts
```

### 运行方式

#### 方式一：GUI界面
```bash
python code/gui_main.py
```

#### 方式二：命令行
```bash
python code/run_all.py
```

#### 方式三：单独运行模块
```bash
python code/01_data_crawl.py      # 数据爬取
python code/02_data_simulate.py   # 数据模拟
python code/03_data_preprocess.py # 数据预处理
python code/04_traffic_analysis.py # 流量分析
python code/05_funnel_analysis.py # 漏斗分析
python code/06_rfm_analysis.py    # RFM分析
python code/07_web_display.py     # Web展示
```

## 输出结果

### 可视化图表
- `日度PV_UV趋势图.png` - 用户访问趋势
- `24小时行为分布图.png` - 用户活跃时段
- `热销商品 TOP10.png` - 热门商品排行
- `用户行为转化漏斗.png` - 转化漏斗图
- `RFM 用户分层饼图.png` - 用户价值分布
- `RFM 指标散点图.png` - RFM指标关系

### 数据表格
- `转化漏斗分析结果.csv` - 漏斗各环节数据
- `RFM 用户分层统计.csv` - 用户分层统计
- `复购率统计.csv` - 复购率数据
- `用户活跃度画像.csv` - 用户活跃度

### 交互式报告
- `用户行为转化漏斗.html` - 交互式漏斗图

## 分析结论

1. **用户行为特征**
   - 用户访问高峰集中在工作日晚间
   - 周末访问量明显高于工作日

2. **转化漏斗**
   - 浏览→加购转化率约15%
   - 加购→下单转化率约30%
   - 下单→支付转化率约85%

3. **用户价值分层**
   - 重要价值用户占比约8%
   - 重要发展用户占比约12%
   - 重要保持用户占比约15%
   - 重要挽留用户占比约65%

4. **复购行为**
   - 整体复购率约28%
   - 高价值用户复购率超过60%

## 扩展方向

- 接入实时数据流
- 增加预测模型
- 集成更多分析维度
- 部署为Web服务
