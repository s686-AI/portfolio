import type { JobData } from "@shared/types";

export function buildAnalysisPrompt(job: JobData): string {
  return `你是一个招聘风险分析专家。请分析以下招聘信息，返回严格的JSON格式结果。

岗位信息：
- 公司名称：${job.companyName}
- 岗位名称：${job.jobTitle}
- 薪资范围：${job.salaryRange}
- 工作地址：${job.workAddress}
- 岗位描述：${job.jobDescription}
- 联系人：${job.contactPerson}

请返回以下JSON格式（不要包含任何其他文字）：
{
  "riskScore": <0-100的数字>,
  "riskLevel": "<safe|suspicious|high>",
  "riskPoints": [
    {"level": "<critical|warning>", "description": "<具体风险描述>"}
  ],
  "questions": {
    "scamAvoidance": ["<防坑避雷问题1>", "<防坑避雷问题2>"],
    "jobSpecific": ["<岗位专属问题1>", "<岗位专属问题2>"],
    "benefits": ["<福利通用问题1>", "<福利通用问题2>"]
  },
  "replyTemplates": {
    "formal": "<稳重版初次打招呼话术>",
    "concise": "<简洁版初次打招呼话术>",
    "proactive": "<主动深挖版初次打招呼话术>"
  }
}

评分标准：
- 90-100：明确欺诈特征（培训贷、收费上岗等）
- 70-89：多项风险指标（薪资异常+描述模糊等）
- 40-69：单向风险指标或存疑特征
- 0-39：正常招聘信息

提问要求：
- scamAvoidance：能暴露虚假招聘的问题（如具体项目、团队成员、办公地址细节）
- jobSpecific：根据该岗位技术栈和业务方向生成专属问题
- benefits：五险一金、年终奖、试用期、加班等标准福利问题

话术要求：
- 三种语气：稳重版（正式礼貌）、简洁版（简短直接）、主动深挖版（展现兴趣多问）
- 结合岗位信息个性化，不要模板化`;
}
