import type { RiskPoint } from "@shared/types";

export function checkBlacklist(companyName: string, blacklist: string[]): RiskPoint[] {
  const points: RiskPoint[] = [];
  const normalized = companyName.toLowerCase().trim();
  for (const entry of blacklist) {
    if (normalized.includes(entry.toLowerCase().trim())) {
      points.push({
        level: "critical",
        description: `企业"${companyName}"在你的黑名单中`,
      });
      break;
    }
  }
  return points;
}
