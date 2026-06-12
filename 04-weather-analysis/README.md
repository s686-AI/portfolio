# 顺德天气数据分析系统

基于真实气象数据的天气分析系统，集成API数据获取、数据库存储和可视化报告生成。

## 功能特性

### API数据集成
- 调用和风天气API获取实时天气数据
- 支持历史数据导入（2022-2024年）
- 自动数据更新

### 数据库存储
- SQLite数据库存储
- 数据去重与唯一性约束
- 索引优化查询性能

### 多维度可视化
- 气温趋势图（最高/最低/平均温度）
- 月度气温热力图
- 风向玫瑰图
- AQI空气质量趋势图

### HTML报告
- 交互式网页报告
- 数据预览表格
- 分析结论展示
- 响应式布局

## 技术栈

- **编程语言：** Python 3.x
- **数据处理：** Pandas, NumPy
- **可视化：** Matplotlib, Seaborn
- **数据库：** SQLite
- **API：** 和风天气API
- **Web：** HTML/CSS

## 项目结构

```
├── weather_analysis.py            # 天气数据分析主程序
├── db_manager.py                  # 数据库管理模块
├── generate_webpage.py            # 网页生成模块
├── run_all.py                     # 一键运行脚本
├── requirements.txt               # 依赖列表
├── shunde_weather.csv             # 历史天气数据
├── weather_report.html            # 生成的HTML报告
├── 顺德天气分析图表.png            # 气温趋势图
├── 顺德月度气温热力图.png          # 热力图
├── 顺德风向玫瑰图.png              # 风向图
└── 顺德 AQI 历史趋势图.png        # AQI趋势图
```

## 安装与使用

### 环境要求

- Python 3.8+
- 依赖库：pandas, matplotlib, seaborn, requests

### 安装依赖

```bash
pip install pandas matplotlib seaborn requests
```

### 配置API

1. 注册和风天气开发者账号
2. 获取API Key
3. 在 `weather_analysis.py` 中修改 `API_KEY` 和 `LOCATION_ID`

### 运行分析

#### 一键运行
```bash
python run_all.py
```

#### 单独运行
```bash
python weather_analysis.py    # 数据分析
python db_manager.py          # 数据库操作
python generate_webpage.py    # 生成网页
```

## 输出结果

### 数据文件
- `shunde_weather.csv` - 原始天气数据
- `shunde.csv` - 清洗后数据
- `weather.db` - SQLite数据库

### 可视化图表
- `顺德天气分析图表.png` - 气温和降水趋势
- `顺德月度气温热力图.png` - 月度气温分布
- `顺德风向玫瑰图.png` - 风向频率统计
- `顺德 AQI 历史趋势图.png` - 空气质量变化

### HTML报告
- `weather_report.html` - 交互式天气报告

## 数据库设计

### 表结构

```sql
CREATE TABLE weather_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL UNIQUE,
    max_temp REAL,
    min_temp REAL,
    avg_temp REAL,
    humidity REAL,
    precipitation REAL,
    wind_speed REAL,
    wind_direction TEXT,
    temp_range REAL,
    aqi INTEGER,
    created_time TEXT DEFAULT CURRENT_TIMESTAMP
);
```

### 索引
- `idx_date` - 日期索引，加速查询

## 分析结论

1. **气温特征**
   - 夏季高温（6-8月），冬季低温（12-2月）
   - 春秋过渡平稳

2. **降水特征**
   - 降水集中在夏季（5-9月）
   - 占全年降水量70%以上

3. **风向特征**
   - 主导风向为南风/东南风
   - 夏季南风频次最高

4. **空气质量**
   - AQI年均值50-80
   - 整体优良，无重度污染

## 扩展方向

- 增加更多城市支持
- 接入更多气象数据源
- 添加预测模型
- 部署为定时任务
