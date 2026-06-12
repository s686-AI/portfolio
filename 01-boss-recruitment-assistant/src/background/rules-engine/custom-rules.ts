import type { RiskPoint } from "@shared/types";

export function checkCustomRules(text: string, customFilters: string[]): RiskPoint[] {
  const points: RiskPoint[] = [];
  const normalized = text.toLowerCase();

  for (const filter of customFilters) {
    if (normalized.includes(filter.toLowerCase())) {
      points.push({
        level: "warning",
        description: `命中自定义过滤规则：${filter}`,
      });
    }
  }

  return points;
}
