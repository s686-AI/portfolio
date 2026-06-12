import type { RiskPoint } from "@shared/types";

const HIGH_RISK_KEYWORDS: { pattern: RegExp; description: string }[] = [
  { pattern: /零基础培训|先学后付|培训贷|收费上岗|培训费/, description: `疑似培训贷，JD含"零基础培训""先学后付"等高危词` },
  { pattern: /无底薪|纯提成|无责任底薪/, description: "无底薪违规岗位" },
  { pattern: /急招急聘|大量招人|常年招聘/, description: "批量招聘特征，疑似中介或人力外包" },
];

const SUSPICIOUS_KEYWORDS: { pattern: RegExp; description: string }[] = [
  { pattern: /人力外包|劳务派遣|外包派遣/, description: "疑似人力外包/劳务派遣岗位" },
  { pattern: /中介|猎头服务费/, description: "疑似中介收费岗位" },
  { pattern: /高薪日结|日结工资|轻松月入/, description: "高薪诱惑特征，需谨慎核实" },
  { pattern: /工作轻松|待遇好|福利好/, description: "JD描述过于笼统模糊，缺少具体职责和要求" },
];

export function detectKeywords(text: string): RiskPoint[] {
  const points: RiskPoint[] = [];
  const normalized = text.toLowerCase();

  for (const { pattern, description } of HIGH_RISK_KEYWORDS) {
    if (pattern.test(normalized)) {
      points.push({ level: "critical", description });
    }
  }

  for (const { pattern, description } of SUSPICIOUS_KEYWORDS) {
    if (pattern.test(normalized)) {
      points.push({ level: "warning", description });
    }
  }

  return points;
}
