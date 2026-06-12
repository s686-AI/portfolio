const pptxgen = require("pptxgenjs");
const fs = require("fs");

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.author = "学生";
pres.title = "基于Python的电商销售数据分析与可视化系统";

// Color palette
const C = {
  dark:    "1A1A2E",  // title bg
  primary: "0F3460",  // deep navy
  secondary: "16213E", // dark blue
  accent:  "E94560",  // coral red accent
  teal:    "0EA5E9",  // sky blue
  light:   "F1F5F9",  // light gray
  white:   "FFFFFF",
  textDark: "1E293B",
  textMuted: "64748B",
  cardBg:  "FFFFFF",
};

// ========== Slide 1: Title ==========
{
  const s = pres.addSlide();
  s.background = { color: C.dark };

  // Accent line left
  s.addShape(pres.shapes.RECTANGLE, {
    x: 0, y: 0, w: 0.08, h: 5.625,
    fill: { color: C.accent }
  });

  // Title
  s.addText("基于Python的电商销售数据分析\n与可视化系统", {
    x: 1.2, y: 1.0, w: 7.5, h: 2.0,
    fontSize: 32, fontFace: "Microsoft YaHei", bold: true,
    color: C.white, lineSpacingMultiple: 1.3,
    margin: 0
  });

  // Subtitle
  s.addText("毕业设计汇报", {
    x: 1.2, y: 3.2, w: 5, h: 0.6,
    fontSize: 20, fontFace: "Microsoft YaHei",
    color: C.teal, margin: 0
  });

  // Info
  s.addText([
    { text: "指导教师：张明远", options: { fontSize: 14, color: C.textMuted, breakLine: true, fontFace: "Microsoft YaHei" } },
    { text: "2026年5月", options: { fontSize: 14, color: C.textMuted, fontFace: "Microsoft YaHei" } },
  ], { x: 1.2, y: 4.2, w: 5, h: 0.6, margin: 0 });
}

// ========== Slide 2: Research Background ==========
{
  const s = pres.addSlide();
  s.background = { color: C.light };

  s.addText("研究背景", {
    x: 0.8, y: 0.4, w: 8, h: 0.7,
    fontSize: 32, fontFace: "Microsoft YaHei", bold: true,
    color: C.primary, margin: 0
  });

  // Three stat cards
  const stats = [
    { num: "18万亿", label: "2025年全国网上零售额（元）" },
    { num: "9.6%", label: "同比增长率" },
    { num: "28%", label: "用户平均复购率" },
  ];
  stats.forEach((st, i) => {
    const cx = 0.8 + i * 2.9;
    s.addShape(pres.shapes.RECTANGLE, {
      x: cx, y: 1.4, w: 2.5, h: 1.2,
      fill: { color: C.white },
      shadow: { type: "outer", blur: 8, offset: 3, color: "000000", opacity: 0.1 },
      rectRadius: 0.1
    });
    s.addText(st.num, {
      x: cx, y: 1.5, w: 2.5, h: 0.6,
      fontSize: 28, bold: true, color: C.accent,
      align: "center", fontFace: "Arial", margin: 0
    });
    s.addText(st.label, {
      x: cx, y: 2.1, w: 2.5, h: 0.4,
      fontSize: 11, color: C.textMuted,
      align: "center", fontFace: "Microsoft YaHei", margin: 0
    });
  });

  // Problem statement
  s.addShape(pres.shapes.RECTANGLE, {
    x: 0.8, y: 2.9, w: 8.4, h: 2.2,
    fill: { color: C.white },
    shadow: { type: "outer", blur: 6, offset: 2, color: "000000", opacity: 0.08 },
    rectRadius: 0.1
  });
  s.addShape(pres.shapes.RECTANGLE, {
    x: 0.8, y: 2.9, w: 0.08, h: 2.2,
    fill: { color: C.teal }
  });
  s.addText("面临的问题", {
    x: 1.2, y: 3.0, w: 7, h: 0.4,
    fontSize: 16, bold: true, color: C.primary,
    fontFace: "Microsoft YaHei", margin: 0
  });
  s.addText([
    { text: "中小型电商企业海量交易数据沉睡在CSV/Excel中，缺乏可视化分析能力", options: { bullet: true, breakLine: true, color: C.textDark } },
    { text: "人工分析效率低下，难以支撑快速运营决策", options: { bullet: true, breakLine: true, color: C.textDark } },
    { text: "现有BI平台部署成本高，不适合中小型企业", options: { bullet: true, color: C.textDark } },
  ], { x: 1.2, y: 3.5, w: 7.5, h: 1.4, fontSize: 14, fontFace: "Microsoft YaHei", lineSpacingMultiple: 1.6 });
}

// ========== Slide 3: System Architecture ==========
{
  const s = pres.addSlide();
  s.background = { color: C.light };

  s.addText("系统架构", {
    x: 0.8, y: 0.4, w: 8, h: 0.7,
    fontSize: 32, fontFace: "Microsoft YaHei", bold: true,
    color: C.primary, margin: 0
  });

  const layers = [
    { name: "报告展示层", desc: "HTML一体化报告页面", color: C.accent },
    { name: "可视化分析层", desc: "Matplotlib + Seaborn 图表生成", color: C.teal },
    { name: "数据处理层", desc: "Pandas 清洗 / 特征工程 / RFM计算", color: "0891B2" },
    { name: "数据存储层", desc: "SQLite 数据库（去重 / 索引 / 查询）", color: "7C3AED" },
    { name: "数据接入层", desc: "CSV 文件读取 → DataFrame", color: C.primary },
  ];

  layers.forEach((layer, i) => {
    const y = 1.3 + i * 0.8;
    s.addShape(pres.shapes.RECTANGLE, {
      x: 1.5, y, w: 7, h: 0.65,
      fill: { color: C.white },
      shadow: { type: "outer", blur: 4, offset: 2, color: "000000", opacity: 0.08 },
      rectRadius: 0.05
    });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 1.5, y, w: 0.12, h: 0.65,
      fill: { color: layer.color }
    });
    s.addText(layer.name, {
      x: 1.9, y, w: 3, h: 0.65,
      fontSize: 15, bold: true, color: C.textDark,
      fontFace: "Microsoft YaHei", valign: "middle", margin: 0
    });
    s.addText(layer.desc, {
      x: 5.0, y, w: 3.3, h: 0.65,
      fontSize: 12, color: C.textMuted,
      fontFace: "Microsoft YaHei", valign: "middle", margin: 0
    });

    // Arrow between layers
    if (i < layers.length - 1) {
      s.addText("▼", {
        x: 4.8, y: y + 0.58, w: 0.5, h: 0.25,
        fontSize: 12, color: C.textMuted, align: "center", margin: 0
      });
    }
  });
}

// ========== Slide 4: Technology Stack ==========
{
  const s = pres.addSlide();
  s.background = { color: C.light };

  s.addText("技术栈", {
    x: 0.8, y: 0.4, w: 8, h: 0.7,
    fontSize: 32, fontFace: "Microsoft YaHei", bold: true,
    color: C.primary, margin: 0
  });

  const techs = [
    { name: "Python", desc: "核心开发语言", icon: "P", color: "3776AB" },
    { name: "Pandas", desc: "数据处理与分析", icon: "D", color: "150458" },
    { name: "Matplotlib", desc: "基础可视化", icon: "M", color: "11557C" },
    { name: "Seaborn", desc: "统计可视化", icon: "S", color: "4C72B0" },
    { name: "SQLite", desc: "轻量数据库", icon: "DB", color: "003B57" },
    { name: "Flask", desc: "Web框架思想", icon: "F", color: "000000" },
  ];

  techs.forEach((tech, i) => {
    const col = i % 3;
    const row = Math.floor(i / 3);
    const cx = 0.8 + col * 3.1;
    const cy = 1.3 + row * 2.0;

    s.addShape(pres.shapes.RECTANGLE, {
      x: cx, y: cy, w: 2.8, h: 1.7,
      fill: { color: C.white },
      shadow: { type: "outer", blur: 6, offset: 2, color: "000000", opacity: 0.08 },
      rectRadius: 0.1
    });
    // Icon circle
    s.addShape(pres.shapes.OVAL, {
      x: cx + 0.15, y: cy + 0.15, w: 0.7, h: 0.7,
      fill: { color: tech.color },
    });
    s.addText(tech.icon, {
      x: cx + 0.15, y: cy + 0.15, w: 0.7, h: 0.7,
      fontSize: 18, bold: true, color: C.white,
      align: "center", valign: "middle", fontFace: "Arial", margin: 0
    });
    s.addText(tech.name, {
      x: cx + 1.0, y: cy + 0.15, w: 1.6, h: 0.4,
      fontSize: 16, bold: true, color: C.textDark,
      fontFace: "Microsoft YaHei", valign: "middle", margin: 0
    });
    s.addText(tech.desc, {
      x: cx + 1.0, y: cy + 0.5, w: 1.6, h: 0.4,
      fontSize: 11, color: C.textMuted,
      fontFace: "Microsoft YaHei", margin: 0
    });
  });
}

// ========== Slide 5: Data Processing ==========
{
  const s = pres.addSlide();
  s.background = { color: C.light };

  s.addText("数据处理流程", {
    x: 0.8, y: 0.4, w: 8, h: 0.7,
    fontSize: 32, fontFace: "Microsoft YaHei", bold: true,
    color: C.primary, margin: 0
  });

  // Flow steps
  const steps = [
    { icon: "1", title: "数据导入", desc: "CSV文件 → DataFrame\n读取订单与用户数据" },
    { icon: "2", title: "数据清洗", desc: "缺失值填充\n异常值检测与处理" },
    { icon: "3", title: "特征工程", desc: "RFM指标计算\n商品关联矩阵构建" },
    { icon: "4", title: "数据存储", desc: "统一汇入SQLite\n去重与索引管理" },
    { icon: "5", title: "可视化输出", desc: "Matplotlib/Seaborn\n生成分析图表" },
  ];

  steps.forEach((step, i) => {
    const cx = 0.5 + i * 1.85;
    // Number circle
    s.addShape(pres.shapes.OVAL, {
      x: cx + 0.45, y: 1.3, w: 0.7, h: 0.7,
      fill: { color: C.teal }
    });
    s.addText(step.icon, {
      x: cx + 0.45, y: 1.3, w: 0.7, h: 0.7,
      fontSize: 22, bold: true, color: C.white,
      align: "center", valign: "middle", fontFace: "Arial", margin: 0
    });
    // Card
    s.addShape(pres.shapes.RECTANGLE, {
      x: cx, y: 2.3, w: 1.6, h: 2.0,
      fill: { color: C.white },
      shadow: { type: "outer", blur: 4, offset: 2, color: "000000", opacity: 0.06 },
      rectRadius: 0.08
    });
    s.addText(step.title, {
      x: cx, y: 2.4, w: 1.6, h: 0.5,
      fontSize: 13, bold: true, color: C.primary,
      align: "center", fontFace: "Microsoft YaHei", margin: 0
    });
    s.addText(step.desc, {
      x: cx + 0.1, y: 2.9, w: 1.4, h: 1.2,
      fontSize: 10, color: C.textMuted,
      align: "center", fontFace: "Microsoft YaHei",
      lineSpacingMultiple: 1.4, margin: 0
    });

    // Arrow between steps
    if (i < steps.length - 1) {
      s.addShape(pres.shapes.RECTANGLE, {
        x: cx + 1.65, y: 1.55, w: 0.15, h: 0.18,
        fill: { color: C.textMuted }
      });
      s.addText("→", {
        x: cx + 1.55, y: 1.45, w: 0.35, h: 0.4,
        fontSize: 16, color: C.textMuted, align: "center", margin: 0
      });
    }
  });

  // Bottom note
  s.addShape(pres.shapes.RECTANGLE, {
    x: 0.8, y: 4.6, w: 8.4, h: 0.7,
    fill: { color: "DBEAFE" },
    rectRadius: 0.08
  });
  s.addText("数据规模：10万条以内，全流程5分钟内完成，一键运行无需人工干预", {
    x: 1.0, y: 4.6, w: 8, h: 0.7,
    fontSize: 12, color: C.primary,
    fontFace: "Microsoft YaHei", valign: "middle", margin: 0
  });
}

// ========== Slide 6: Visualization Charts ==========
{
  const s = pres.addSlide();
  s.background = { color: C.light };

  s.addText("可视化分析图表", {
    x: 0.8, y: 0.4, w: 8, h: 0.7,
    fontSize: 32, fontFace: "Microsoft YaHei", bold: true,
    color: C.primary, margin: 0
  });

  const charts = [
    { name: "月度销售趋势", type: "折线图", desc: "展示全年销售波动" },
    { name: "品类销量对比", type: "柱状图", desc: "识别热销/滞销品类" },
    { name: "地域分布", type: "热力图", desc: "用户地理集中度" },
    { name: "复购率", type: "饼图", desc: "用户留存结构" },
    { name: "RFM分层", type: "气泡图", desc: "用户价值分层" },
    { name: "品类关联", type: "热力图", desc: "交叉销售机会" },
    { name: "支付方式", type: "环形图", desc: "支付偏好分布" },
  ];

  charts.forEach((ch, i) => {
    const col = i % 2;
    const row = Math.floor(i / 2);
    const cx = 0.8 + col * 4.5;
    const cy = 1.2 + row * 1.05;

    s.addShape(pres.shapes.RECTANGLE, {
      x: cx, y: cy, w: 4.0, h: 0.9,
      fill: { color: C.white },
      shadow: { type: "outer", blur: 3, offset: 1, color: "000000", opacity: 0.06 },
      rectRadius: 0.06
    });
    s.addShape(pres.shapes.RECTANGLE, {
      x: cx, y: cy, w: 0.06, h: 0.9,
      fill: { color: C.teal }
    });
    s.addText(ch.name, {
      x: cx + 0.2, y: cy, w: 2.2, h: 0.9,
      fontSize: 13, bold: true, color: C.textDark,
      fontFace: "Microsoft YaHei", valign: "middle", margin: 0
    });
    s.addText(ch.type, {
      x: cx + 2.4, y: cy, w: 1.2, h: 0.9,
      fontSize: 11, bold: true, color: C.accent,
      fontFace: "Microsoft YaHei", valign: "middle", margin: 0
    });
    s.addText(ch.desc, {
      x: cx + 0.2, y: cy + 0.5, w: 3.5, h: 0.35,
      fontSize: 10, color: C.textMuted,
      fontFace: "Microsoft YaHei", margin: 0
    });
  });
}

// ========== Slide 7: Sales Analysis ==========
{
  const s = pres.addSlide();
  s.background = { color: C.light };

  s.addText("销售趋势分析", {
    x: 0.8, y: 0.4, w: 8, h: 0.7,
    fontSize: 32, fontFace: "Microsoft YaHei", bold: true,
    color: C.primary, margin: 0
  });

  // Monthly sales bar chart
  s.addChart(pres.charts.BAR, [{
    name: "月度销售额（万元）",
    labels: ["1月","2月","3月","4月","5月","6月","7月","8月","9月","10月","11月","12月"],
    values: [62, 48, 75, 80, 88, 118, 95, 92, 105, 112, 156, 145]
  }], {
    x: 0.5, y: 1.2, w: 5.5, h: 3.2,
    barDir: "col",
    chartColors: [C.teal],
    chartArea: { fill: { color: C.white }, roundedCorners: true },
    catAxisLabelColor: C.textMuted,
    valAxisLabelColor: C.textMuted,
    valGridLine: { color: "E2E8F0", size: 0.5 },
    catGridLine: { style: "none" },
    showValue: false,
    showLegend: false,
    title: "全年月度销售额",
    showTitle: true,
  });

  // Key findings
  const findings = [
    { label: "下半年销售额", value: "约为上半年1.6倍" },
    { label: "6月峰值", value: "618大促环比+35%" },
    { label: "11月峰值", value: "双十一全年最高" },
    { label: "淡季", value: "1-2月春节假期" },
  ];
  findings.forEach((f, i) => {
    const cy = 1.3 + i * 0.95;
    s.addShape(pres.shapes.RECTANGLE, {
      x: 6.4, y: cy, w: 3.2, h: 0.8,
      fill: { color: C.white },
      shadow: { type: "outer", blur: 3, offset: 1, color: "000000", opacity: 0.06 },
      rectRadius: 0.06
    });
    s.addText(f.label, {
      x: 6.55, y: cy, w: 3, h: 0.35,
      fontSize: 11, color: C.textMuted,
      fontFace: "Microsoft YaHei", margin: 0
    });
    s.addText(f.value, {
      x: 6.55, y: cy + 0.3, w: 3, h: 0.4,
      fontSize: 14, bold: true, color: C.accent,
      fontFace: "Microsoft YaHei", margin: 0
    });
  });

  s.addText("提示：大促前应提前一个月备货，以承接爆发式增长订单", {
    x: 0.8, y: 4.8, w: 8.4, h: 0.5,
    fontSize: 11, italic: true, color: C.textMuted,
    fontFace: "Microsoft YaHei", margin: 0
  });
}

// ========== Slide 8: User Behavior ==========
{
  const s = pres.addSlide();
  s.background = { color: C.light };

  s.addText("用户行为分析", {
    x: 0.8, y: 0.4, w: 8, h: 0.7,
    fontSize: 32, fontFace: "Microsoft YaHei", bold: true,
    color: C.primary, margin: 0
  });

  // Repurchase rate pie chart
  s.addChart(pres.charts.PIE, [{
    name: "用户类型",
    labels: ["复购用户", "单次用户"],
    values: [28, 72]
  }], {
    x: 0.3, y: 1.2, w: 4.5, h: 3.0,
    chartColors: [C.teal, "CBD5E1"],
    showPercent: true,
    showLegend: true,
    legendPos: "b",
    title: "用户复购率分布",
    showTitle: true,
  });

  // RFM segments
  const segments = [
    { name: "核心价值用户", pct: "12%", desc: "贡献45%销售额", color: C.accent, detail: "R<30天 F>=3次 M>=500元" },
    { name: "潜力用户", pct: "38%", desc: "增长空间最大", color: C.teal, detail: "R 30~90天 F 1~2次" },
    { name: "流失风险用户", pct: "50%", desc: "需精准召回", color: "94A3B8", detail: "R>90天 F=1次" },
  ];

  segments.forEach((seg, i) => {
    const cy = 1.3 + i * 1.3;
    s.addShape(pres.shapes.RECTANGLE, {
      x: 5.5, y: cy, w: 4.2, h: 1.1,
      fill: { color: C.white },
      shadow: { type: "outer", blur: 4, offset: 2, color: "000000", opacity: 0.06 },
      rectRadius: 0.08
    });
    // Color bar
    s.addShape(pres.shapes.RECTANGLE, {
      x: 5.5, y: cy, w: 0.1, h: 1.1,
      fill: { color: seg.color }
    });
    s.addText(seg.pct, {
      x: 5.8, y: cy + 0.05, w: 0.8, h: 0.6,
      fontSize: 22, bold: true, color: seg.color,
      fontFace: "Arial", valign: "middle", margin: 0
    });
    s.addText(seg.name, {
      x: 6.7, y: cy, w: 2.8, h: 0.45,
      fontSize: 14, bold: true, color: C.textDark,
      fontFace: "Microsoft YaHei", valign: "bottom", margin: 0
    });
    s.addText(seg.desc, {
      x: 6.7, y: cy + 0.4, w: 2.8, h: 0.3,
      fontSize: 11, color: C.textMuted,
      fontFace: "Microsoft YaHei", margin: 0
    });
    s.addText(seg.detail, {
      x: 6.7, y: cy + 0.7, w: 2.8, h: 0.3,
      fontSize: 10, color: C.textMuted,
      fontFace: "Microsoft YaHei", margin: 0
    });
  });
}

// ========== Slide 9: Product Association ==========
{
  const s = pres.addSlide();
  s.background = { color: C.light };

  s.addText("商品关联与地域分析", {
    x: 0.8, y: 0.4, w: 8, h: 0.7,
    fontSize: 32, fontFace: "Microsoft YaHei", bold: true,
    color: C.primary, margin: 0
  });

  // Association data
  const assocData = [
    { pair: "数码家电 + 数码配件", rate: "8.5%", action: "搭配推荐" },
    { pair: "服装鞋包 + 个护美妆", rate: "6.2%", action: "交叉营销" },
    { pair: "食品饮料 + 日用百货", rate: "5.4%", action: "组合优惠" },
  ];

  s.addText("商品关联TOP3", {
    x: 0.8, y: 1.2, w: 4, h: 0.4,
    fontSize: 16, bold: true, color: C.primary,
    fontFace: "Microsoft YaHei", margin: 0
  });

  assocData.forEach((item, i) => {
    const cy = 1.7 + i * 0.7;
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.8, y: cy, w: 4.2, h: 0.6,
      fill: { color: C.white },
      shadow: { type: "outer", blur: 3, offset: 1, color: "000000", opacity: 0.06 },
      rectRadius: 0.05
    });
    s.addText(item.pair, {
      x: 1.0, y: cy, w: 2.5, h: 0.6,
      fontSize: 11, color: C.textDark,
      fontFace: "Microsoft YaHei", valign: "middle", margin: 0
    });
    s.addText(item.rate, {
      x: 3.5, y: cy, w: 0.7, h: 0.6,
      fontSize: 14, bold: true, color: C.accent,
      fontFace: "Arial", valign: "middle", margin: 0
    });
    s.addText(item.action, {
      x: 4.2, y: cy, w: 0.8, h: 0.6,
      fontSize: 10, color: C.teal, bold: true,
      fontFace: "Microsoft YaHei", valign: "middle", margin: 0
    });
  });

  // Regional data
  const regions = [
    { province: "广东", share: "19%" },
    { province: "浙江", share: "14%" },
    { province: "江苏", share: "11%" },
    { province: "北京", share: "8%" },
    { province: "上海", share: "5%" },
  ];

  s.addText("地域销售额TOP5", {
    x: 5.5, y: 1.2, w: 4, h: 0.4,
    fontSize: 16, bold: true, color: C.primary,
    fontFace: "Microsoft YaHei", margin: 0
  });

  regions.forEach((r, i) => {
    const cy = 1.7 + i * 0.6;
    const barW = parseFloat(r.share) / 19 * 3.5;
    s.addShape(pres.shapes.RECTANGLE, {
      x: 6.0, y: cy, w: barW, h: 0.45,
      fill: { color: C.teal },
      rectRadius: 0.03
    });
    s.addText(r.province, {
      x: 5.5, y: cy, w: 0.5, h: 0.45,
      fontSize: 11, color: C.textDark,
      fontFace: "Microsoft YaHei", valign: "middle", margin: 0
    });
    s.addText(r.share, {
      x: 6.0 + barW + 0.1, y: cy, w: 0.8, h: 0.45,
      fontSize: 12, bold: true, color: C.textDark,
      fontFace: "Arial", valign: "middle", margin: 0
    });
  });

  // Insight
  s.addShape(pres.shapes.RECTANGLE, {
    x: 0.8, y: 4.2, w: 8.4, h: 1.0,
    fill: { color: "DBEAFE" },
    rectRadius: 0.08
  });
  s.addText([
    { text: "关键洞察：", options: { bold: true, fontSize: 12, color: C.primary, breakLine: true } },
    { text: "一线城市+沿海地区贡献57%销售额；新一线城市年增长率超25%，是未来增长主力", options: { fontSize: 11, color: C.textDark } },
  ], { x: 1.0, y: 4.2, w: 8, h: 1.0, fontFace: "Microsoft YaHei", valign: "middle", margin: 0 });
}

// ========== Slide 10: Conclusions ==========
{
  const s = pres.addSlide();
  s.background = { color: C.dark };

  s.addShape(pres.shapes.RECTANGLE, {
    x: 0, y: 0, w: 0.08, h: 5.625,
    fill: { color: C.accent }
  });

  s.addText("总结与展望", {
    x: 0.8, y: 0.3, w: 8, h: 0.7,
    fontSize: 32, fontFace: "Microsoft YaHei", bold: true,
    color: C.white, margin: 0
  });

  // Summary points
  const points = [
    { title: "系统成果", desc: "Python全流程自动化：数据接入 → 清洗 → 分析 → 可视化 → HTML报告" },
    { title: "核心发现", desc: "季节性波动明显，下半年销售额为上半年1.6倍；核心用户12%贡献45%收入" },
    { title: "实用价值", desc: "低成本部署、一键运行、无需人工干预，适合中小电商数据化运营" },
    { title: "未来方向", desc: "NLP情感分析 · 时间序列预测 · 实时Web看板 · SKU级精细分析" },
  ];

  points.forEach((pt, i) => {
    const cy = 1.2 + i * 1.05;
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.8, y: cy, w: 8.4, h: 0.9,
      fill: { color: C.secondary },
      rectRadius: 0.06
    });
    s.addText(pt.title, {
      x: 1.2, y: cy, w: 2, h: 0.9,
      fontSize: 14, bold: true, color: C.teal,
      fontFace: "Microsoft YaHei", valign: "middle", margin: 0
    });
    s.addText(pt.desc, {
      x: 3.2, y: cy, w: 5.8, h: 0.9,
      fontSize: 13, color: C.white,
      fontFace: "Microsoft YaHei", valign: "middle", margin: 0
    });
  });

  s.addText("谢谢聆听", {
    x: 0.8, y: 4.8, w: 8.4, h: 0.5,
    fontSize: 18, color: C.textMuted,
    fontFace: "Microsoft YaHei", align: "center", margin: 0
  });
}

// Save
const outPath = "d:/rag_project/docs/电商数据分析汇报.pptx";
pres.writeFile({ fileName: outPath }).then(() => {
  console.log("PPT generated: " + outPath);
}).catch(err => {
  console.error("Error:", err);
});
