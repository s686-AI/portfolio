const AD_PATTERNS = [/点击查看详情/g, /立即投递/g, /查看更多/g, /收藏该职位/g];

export function cleanJobText(text: string): string {
  let cleaned = text
    .replace(/<[^>]*>/g, "")
    .replace(/[\u200B-\u200F\u2028-\u202F\u2060-\u206F\uFEFF]/g, "")
    .replace(/\s+/g, " ")
    .trim();

  for (const pattern of AD_PATTERNS) {
    cleaned = cleaned.replace(pattern, "");
  }

  return cleaned.replace(/\s+/g, " ").trim();
}
