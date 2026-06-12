import type { ChatContext } from "@shared/types";

export function buildChatReplyPrompt(context: ChatContext): string {
  const messageLines = context.messages
    .map((m) => `[${m.sender === "recruiter" ? "招聘方" : "我"}] ${m.text}`)
    .join("\n");

  return `你是一个求职沟通专家。请根据以下对话上下文，为求职者生成合适的回复。

对话上下文：
${messageLines}

${context.recruiterName ? `招聘方：${context.recruiterName}` : ""}
${context.companyName ? `公司：${context.companyName}` : ""}
${context.jobTitle ? `岗位：${context.jobTitle}` : ""}

请返回以下JSON格式（不要包含任何其他文字）：
{
  "replies": {
    "formal": "<稳重版回复>",
    "concise": "<简洁版回复>",
    "proactive": "<主动深挖版回复>"
  },
  "contextSummary": "<对话要点摘要>"
}

回复要求：
- 三种语气：稳重版（正式礼貌）、简洁版（简短直接）、主动深挖版（展现兴趣多问）
- 回复内容要结合对话上下文，不要答非所问
- 保持自然流畅的对话风格
- 如果招聘方提了问题，回复中要正面回答`;
}
