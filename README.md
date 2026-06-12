# 苏钊 - 个人项目作品集

> 数据分析 | Chrome扩展开发 | 自动化工具

## 项目列表

### 1. [Boss招聘助手](./01-boss-recruitment-assistant/) - Chrome浏览器扩展

**技术栈：** TypeScript, React 18, Vite, Tailwind CSS, Chrome Extension Manifest V3

一个智能招聘辅助工具，帮助求职者在Boss直聘平台上：
- **虚假招聘风险检测** - 基于规则引擎实时分析职位风险
- **AI智能回复生成** - 集成MiMo API生成面试话术
- **职位信息提取** - 自动解析职位详情、薪资范围、公司信息
- **风险高亮标记** - 在页面上直接标记高风险职位

**核心特性：**
- 模块化架构：Background Service Worker + Content Script + Side Panel
- 规则引擎：黑名单检测、关键词过滤、薪资分析、自定义规则
- AI集成：支持MiMo/Anthropic API，流式响应，重试机制
- 测试覆盖：使用Vitest进行单元测试

---

### 2. [电商用户行为分析系统](./02-ecommerce-analysis/) - 数据分析全流程

**技术栈：** Python, Pandas, Matplotlib, Seaborn, SQLite, Tkinter

完整的电商数据分析系统，实现从数据采集到可视化展示的全流程：
- **数据爬取** - 爬取图书电商商品数据（72条）
- **数据模拟** - 生成2万条用户行为数据
- **数据预处理** - 清洗、去重、异常值处理
- **流量分析** - 日度PV/UV趋势、24小时行为分布
- **漏斗分析** - 用户行为转化漏斗图
- **RFM分析** - 用户价值分层、复购率统计

**核心特性：**
- GUI桌面应用（Tkinter）
- Web可视化报告（HTML）
- 交互式图表（Pyecharts）
- 一键运行全流程

---

### 3. [学生成绩数据分析系统](./03-student-grade-analysis/) - 教育数据分析

**技术栈：** Python, Pandas, Matplotlib, Seaborn

针对学生成绩数据的多维度分析系统：
- **数据清洗** - 自动处理缺失值、异常值、重复数据
- **基础统计** - 各科平均分、最高分、最低分、标准差
- **可视化分析** - 柱状图、箱线图、热力图、饼图
- **相关性分析** - 科目成绩相关性矩阵

**核心特性：**
- 模块化设计（数据加载、分析、可视化分离）
- 高清图表输出（300 DPI）
- 自动清理旧图表
- Excel分析报告导出

---

### 4. [顺德天气数据分析系统](./04-weather-analysis/) - 气象数据可视化

**技术栈：** Python, Pandas, Matplotlib, Seaborn, SQLite, 和风天气API

基于真实气象数据的天气分析系统：
- **API集成** - 调用和风天气API获取实时数据
- **历史数据分析** - 2022-2024年AQI趋势分析
- **多维度可视化** - 气温趋势、热力图、风向玫瑰图、AQI趋势
- **数据库存储** - SQLite存储历史数据

**核心特性：**
- HTML交互式报告
- 数据库存储与查询
- 多种图表类型（趋势图、热力图、玫瑰图）
- 自动化报告生成

---

### 5. [校园学生消费行为分析系统](./05-campus-consumption-analysis/) - 消费数据分析

**技术栈：** Python, Pandas, Matplotlib, SQLite, Tkinter

针对校园消费数据的分析系统：
- **数据清洗** - 电商数据映射为校园消费场景
- **消费分析** - 各场所消费总额、男女消费对比
- **金额分布** - 单次消费分布、金额区间统计
- **数据库存储** - SQLite存储清洗后数据

**核心特性：**
- GUI桌面应用
- HTML可视化报告
- 数据库集成
- 一键全流程分析

---

### 6. [论文/PPT自动生成工具](./06-thesis-ppt-generator/) - 文档自动化

**技术栈：** Node.js, docx, pptxgenjs

自动化生成毕业论文Word文档和答辩PPT：
- **论文生成** - 基于JSON数据自动生成格式规范的Word文档
- **PPT生成** - 自动生成答辩幻灯片
- **数据写入** - Python脚本准备结构化数据

**核心特性：**
- 标准格式（页边距、行距、字体规范）
- 自动生成目录、页眉页脚
- 专业配色方案
- 批量处理能力

---

## 技术能力总结

| 技术领域 | 掌握技术 |
|---------|---------|
| **编程语言** | Python, TypeScript, JavaScript, Node.js |
| **数据分析** | Pandas, NumPy, Matplotlib, Seaborn |
| **数据库** | SQLite, SQL |
| **前端开发** | React, HTML/CSS, Tailwind CSS, Vite |
| **浏览器扩展** | Chrome Extension Manifest V3 |
| **AI集成** | OpenAI API, MiMo API, 流式响应 |
| **开发工具** | Git, GitHub CLI, VS Code, PyCharm |
| **文档处理** | docx, pptxgenjs, PDF生成 |

---

## 联系方式

- GitHub: [s686-AI](https://github.com/s686-AI)
- Email: 3028222303@qq.com

---

*此作品集展示了在数据分析、全栈开发和自动化工具方面的综合能力。*
