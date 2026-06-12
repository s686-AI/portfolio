# 论文/PPT自动生成工具

自动化生成毕业论文Word文档和答辩PPT的工具集。

## 功能特性

### 论文生成
- 基于JSON数据自动生成格式规范的Word文档
- 标准格式：页边距、行距、字体规范
- 自动生成封面、摘要、目录
- 支持中英文摘要
- 参考文献格式化

### PPT生成
- 自动生成答辩幻灯片
- 专业配色方案
- 自动排版与布局
- 支持多种幻灯片类型

### 数据准备
- Python脚本准备结构化数据
- JSON格式数据输入
- 批量处理能力

## 技术栈

- **运行环境：** Node.js
- **文档生成：** docx (Word文档)
- **PPT生成：** pptxgenjs
- **数据处理：** Python (write_data.py)

## 项目结构

```
├── generate_thesis.js             # 论文生成脚本
├── generate_ppt.js                # PPT生成脚本
├── write_data.py                  # 数据准备脚本
└── thesis_data.json               # 论文数据（需自行生成）
```

## 安装与使用

### 环境要求

- Node.js 16+
- Python 3.8+（用于数据准备）

### 安装依赖

```bash
npm install docx pptxgenjs
pip install json
```

### 使用步骤

#### 1. 准备数据

```bash
python write_data.py
```

这会生成 `thesis_data.json` 文件，包含论文的结构化数据。

#### 2. 生成论文

```bash
node generate_thesis.js
```

生成的Word文档将保存为 `毕业论文.docx`。

#### 3. 生成PPT

```bash
node generate_ppt.js
```

生成的PPT将保存为 `答辩PPT.pptx`。

## 数据格式

### thesis_data.json 结构

```json
{
  "cover": {
    "school": "XX职业学院",
    "title": "基于Python的电商销售数据分析与可视化系统",
    "department": "信息技术学院",
    "major": "23级计算机应用技术",
    "studentId": "",
    "studentName": "",
    "advisor": "张明远",
    "date": "2026年5月20日"
  },
  "abstract_cn": [
    "随着电子商务的迅猛发展...",
    "为此，本文设计并实现了一套..."
  ],
  "abstract_cn_keywords": "Python；电商数据；数据可视化；Pandas；Matplotlib；RFM分析；SQLite",
  "abstract_en": [
    "With the rapid development of e-commerce...",
    "To address this issue, this paper..."
  ],
  "abstract_en_keywords": "Python; E-commerce Data; Data Visualization; Pandas; Matplotlib; RFM Analysis; SQLite",
  "chapters": [
    {
      "title": "绪论",
      "sections": [
        {
          "title": "研究背景",
          "content": ["互联网信息技术与物流网络的深度融合..."]
        }
      ]
    }
  ],
  "references": [
    "[1] Chen, et al. (2020). Sentiment Analysis of E-commerce Reviews...",
    "[2] Wang, et al. (2021). RFM-based User Segmentation..."
  ]
}
```

## 论文格式规范

### 页面设置
- 纸张大小：A4 (11906 x 16838)
- 页边距：上1440、右1260、下1440、左1260（单位：twips）
- 行距：360（单位：twips）
- 首行缩进：480（单位：twips）

### 字体规范
- 标题：SimHei（黑体）
- 正文：SimSun（宋体）
- 英文：Times New Roman

### 章节结构
- 封面
- 中文摘要
- 英文摘要
- 目录
- 第1章 绪论
  - 1.1 研究背景
  - 1.2 国内外研究现状
  - 1.3 研究内容与方法
- 第2章 相关技术介绍
- 第3章 系统需求分析与设计
- 第4章 系统实现
- 第5章 系统测试与结果分析
- 结论
- 参考文献
- 致谢

## PPT设计

### 配色方案
- 主色调：深蓝 (#1A1A2E, #0F3460)
- 强调色：珊瑚红 (#E94560)
- 辅助色：天蓝 (#0EA5E9)
- 背景色：浅灰 (#F1F5F9)

### 幻灯片类型
1. **封面页** - 标题、副标题、作者信息
2. **目录页** - 章节导航
3. **内容页** - 文字与图表
4. **图表页** - 数据可视化
5. **总结页** - 结论与展望
6. **致谢页** - 感谢语

## 扩展方向

- 支持更多论文格式（本科、硕士、博士）
- 增加图表自动生成
- 集成参考文献管理
- 支持LaTeX输出
- 添加模板库
