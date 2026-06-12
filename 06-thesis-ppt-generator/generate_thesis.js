const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun,
  Header, Footer, AlignmentType, HeadingLevel,
  PageNumber, PageBreak, LevelFormat
} = require("docx");

const data = JSON.parse(fs.readFileSync("d:/rag_project/thesis_data.json", "utf-8"));

const pageSize = { width: 11906, height: 16838 };
const pageMargins = { top: 1440, right: 1260, bottom: 1440, left: 1260 };
const lineSpacing = 360;
const indentFirst = 480;

function p(text, runOpts = {}, paraOpts = {}) {
  return new Paragraph({
    children: [new TextRun({ text, ...runOpts })],
    spacing: { line: lineSpacing },
    ...paraOpts,
  });
}

function heading(text, level) {
  return new Paragraph({
    heading: level,
    children: [new TextRun({ text, font: "SimHei", bold: true })],
    spacing: { before: 360, after: 240 },
  });
}

function para(text) {
  return new Paragraph({
    spacing: { line: lineSpacing },
    indent: { firstLine: indentFirst },
    children: [new TextRun(text)],
  });
}

function numberedPara(text) {
  return new Paragraph({
    numbering: { reference: "nums", level: 0 },
    spacing: { line: 320 },
    children: [new TextRun(text)],
  });
}

function emptyPara() {
  return new Paragraph({ children: [new TextRun("")], spacing: { line: 300 } });
}

function dataByTag(tag) {
  return data.filter(d => d[0] === tag).map(d => para(d[1]));
}

function coverSection() {
  return {
    properties: { page: { size: pageSize, margin: pageMargins } },
    children: [
      emptyPara(), emptyPara(), emptyPara(), emptyPara(), emptyPara(),
      p("深圳职业学院", { size: 36, font: "SimHei", bold: true }, { alignment: AlignmentType.CENTER }),
      emptyPara(), emptyPara(),
      p("毕  业  论  文", { size: 44, font: "SimHei", bold: true }, { alignment: AlignmentType.CENTER }),
      emptyPara(), emptyPara(), emptyPara(),
      p("课题名称：基于Python的电商销售数据分析与可视化系统设计与实现", { size: 24, font: "SimHei" }, { alignment: AlignmentType.CENTER }),
      emptyPara(),
      p("系    别：信息技术学院", { size: 22, font: "SimSun" }, { alignment: AlignmentType.CENTER }),
      emptyPara(),
      p("年级专业：23级计算机应用技术", { size: 22, font: "SimSun" }, { alignment: AlignmentType.CENTER }),
      emptyPara(),
      p("学    号：", { size: 22, font: "SimSun" }, { alignment: AlignmentType.CENTER }),
      emptyPara(),
      p("学生姓名：", { size: 22, font: "SimSun" }, { alignment: AlignmentType.CENTER }),
      emptyPara(),
      p("指导教师：张明远", { size: 22, font: "SimSun" }, { alignment: AlignmentType.CENTER }),
      emptyPara(),
      p("完成时间：2026年5月20日", { size: 22, font: "SimSun" }, { alignment: AlignmentType.CENTER }),
    ]
  };
}

function abstractSection() {
  return {
    properties: { page: { size: pageSize, margin: pageMargins } },
    headers: {
      default: new Header({ children: [
        new Paragraph({ children: [new TextRun("XX职业学院毕业论文", { size: 18, font: "SimSun", italics: true })], alignment: AlignmentType.CENTER })
      ] })
    },
    footers: {
      default: new Footer({ children: [
        new Paragraph({ children: [new TextRun({ children: [PageNumber.CURRENT], size: 18 })], alignment: AlignmentType.CENTER })
      ] })
    },
    children: [
      heading("摘要", HeadingLevel.HEADING_1),
      emptyPara(),
      ...dataByTag("abs_cn"),
      ...data.filter(d => d[0] === "abs_cn_kw").map(d =>
        new Paragraph({
          spacing: { line: 320 },
          children: [
            new TextRun({ text: "关键词：", font: "SimHei", bold: true }),
            new TextRun(d[1].replace("关键词：", ""))
          ]
        })
      ),
      emptyPara(), emptyPara(), emptyPara(),
      heading("Abstract", HeadingLevel.HEADING_1),
      emptyPara(),
      ...dataByTag("abs_en"),
      ...data.filter(d => d[0] === "abs_en_kw").map(d =>
        new Paragraph({
          spacing: { line: 320 },
          children: [
            new TextRun({ text: "Keywords: ", font: "SimHei", bold: true }),
            new TextRun(d[1].replace("Keywords: ", ""))
          ]
        })
      ),
    ]
  };
}

function ch1Section() {
  return {
    properties: { page: { size: pageSize, margin: pageMargins } },
    children: [
      heading("第1章 绪论", HeadingLevel.HEADING_1),
      heading("1.1 研究背景", HeadingLevel.HEADING_2),
      ...dataByTag("ch1_1"),
      emptyPara(),
      heading("1.2 国内外研究现状", HeadingLevel.HEADING_2),
      ...dataByTag("ch1_2"),
    ]
  };
}

function ch2Section() {
  return {
    properties: { page: { size: pageSize, margin: pageMargins } },
    children: [
      heading("第2章 相关技术与工具介绍", HeadingLevel.HEADING_1),
      heading("2.1 Python", HeadingLevel.HEADING_2),
      ...dataByTag("ch2_1"),
      emptyPara(),
      heading("2.2 Pandas", HeadingLevel.HEADING_2),
      ...dataByTag("ch2_2"),
      emptyPara(),
      heading("2.3 Matplotlib", HeadingLevel.HEADING_2),
      ...dataByTag("ch2_3"),
      emptyPara(),
      heading("2.4 Seaborn", HeadingLevel.HEADING_2),
      ...dataByTag("ch2_4"),
      emptyPara(),
      heading("2.5 SQLite", HeadingLevel.HEADING_2),
      ...dataByTag("ch2_5"),
      emptyPara(),
      heading("2.6 Flask", HeadingLevel.HEADING_2),
      ...dataByTag("ch2_6"),
    ]
  };
}

function ch3Section() {
  return {
    properties: { page: { size: pageSize, margin: pageMargins } },
    children: [
      heading("第3章 系统分析", HeadingLevel.HEADING_1),
      heading("3.1 需求分析", HeadingLevel.HEADING_2),
      heading("3.1.1 功能性需求", HeadingLevel.HEADING_2),
      ...dataByTag("ch3_1_1"),
      emptyPara(),
      heading("3.1.2 非功能性需求", HeadingLevel.HEADING_2),
      ...dataByTag("ch3_1_2"),
      emptyPara(),
      heading("3.2 业务分析", HeadingLevel.HEADING_2),
      p("从电商运营的业务视角出发，系统需要回答以下核心问题："),
      ...data.filter(d => d[0] === "ch3_2_q").map(d => numberedPara(d[1])),
      ...dataByTag("ch3_2"),
      emptyPara(),
      heading("3.3 可行性分析", HeadingLevel.HEADING_2),
      ...dataByTag("ch3_3"),
    ]
  };
}

function ch4Section() {
  return {
    properties: { page: { size: pageSize, margin: pageMargins } },
    children: [
      heading("第4章 系统设计与实现", HeadingLevel.HEADING_1),
      heading("4.1 系统架构", HeadingLevel.HEADING_2),
      ...dataByTag("ch4_1"),
      emptyPara(),
      heading("4.2 数据接入", HeadingLevel.HEADING_2),
      ...dataByTag("ch4_2"),
      emptyPara(),
      heading("4.3 数据存储", HeadingLevel.HEADING_2),
      ...dataByTag("ch4_3"),
      emptyPara(),
      heading("4.4 数据处理", HeadingLevel.HEADING_2),
      ...dataByTag("ch4_4"),
      emptyPara(),
      heading("4.5 可视化实现", HeadingLevel.HEADING_2),
      ...dataByTag("ch4_5"),
      emptyPara(),
      heading("4.6 报告生成", HeadingLevel.HEADING_2),
      ...dataByTag("ch4_6"),
    ]
  };
}

function ch5Section() {
  return {
    properties: { page: { size: pageSize, margin: pageMargins } },
    children: [
      heading("第5章 系统运行与结果分析", HeadingLevel.HEADING_1),
      heading("5.1 销售趋势分析", HeadingLevel.HEADING_2),
      ...dataByTag("ch5_1"),
      emptyPara(),
      heading("5.2 商品结构分析", HeadingLevel.HEADING_2),
      ...dataByTag("ch5_2"),
      emptyPara(),
      heading("5.3 用户地域分析", HeadingLevel.HEADING_2),
      ...dataByTag("ch5_3"),
      emptyPara(),
      heading("5.4 用户行为分析", HeadingLevel.HEADING_2),
      ...dataByTag("ch5_4"),
      emptyPara(),
      heading("5.5 商品关联分析", HeadingLevel.HEADING_2),
      ...dataByTag("ch5_5"),
      emptyPara(),
      heading("5.6 运营建议", HeadingLevel.HEADING_2),
      ...dataByTag("ch5_6"),
    ]
  };
}

function conclusionSection() {
  return {
    properties: { page: { size: pageSize, margin: pageMargins } },
    children: [
      heading("结论", HeadingLevel.HEADING_1),
      ...dataByTag("concl"),
    ]
  };
}

function referencesSection() {
  return {
    properties: { page: { size: pageSize, margin: pageMargins } },
    children: [
      heading("参考文献", HeadingLevel.HEADING_1),
      emptyPara(),
      ...data.filter(d => d[0] === "ref").map(d => p(d[1], { size: 21 })),
    ]
  };
}

function thanksSection() {
  return {
    properties: { page: { size: pageSize, margin: pageMargins } },
    children: [
      heading("致谢", HeadingLevel.HEADING_1),
      emptyPara(),
      ...dataByTag("thanks"),
    ]
  };
}

function main() {
  const numConfig = {
    reference: "nums",
    levels: [{
      level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 720, hanging: 360 } } }
    }],
  };

  const doc = new Document({
    styles: {
      default: { document: { run: { font: "SimSun", size: 24 } } },
      paragraphStyles: [
        {
          id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
          run: { size: 32, bold: true, font: "SimHei" },
          paragraph: { spacing: { before: 360, after: 240 }, outlineLevel: 0 },
        },
        {
          id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
          run: { size: 28, bold: true, font: "SimHei" },
          paragraph: { spacing: { before: 240, after: 180 }, outlineLevel: 1 },
        },
      ],
    },
    numbering: { config: [numConfig] },
    sections: [
      coverSection(),
      abstractSection(),
      ch1Section(),
      ch2Section(),
      ch3Section(),
      ch4Section(),
      ch5Section(),
      conclusionSection(),
      referencesSection(),
      thanksSection(),
    ],
  });

  Packer.toBuffer(doc).then(buf => {
    const outPath = "d:/rag_project/docs/基于Python的电商销售数据分析与可视化系统.docx";
    fs.writeFileSync(outPath, buf);
    console.log("Document generated: " + outPath);
  });
}

main();
