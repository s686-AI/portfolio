import type { JobData, LocalRiskResult } from "@shared/types";
import { RISK_SCORE_THRESHOLD } from "@shared/constants";
import { checkBlacklist } from "./blacklist";
import { detectKeywords } from "./keyword-detector";
import { analyzeSalary } from "./salary-analyzer";
import { checkCustomRules } from "./custom-rules";

export class RulesEngine {
  analyze(job: JobData, blacklist: string[], customFilters: string[] = []): LocalRiskResult {
    const allText = `${job.jobTitle} ${job.jobDescription} ${job.companyName} ${job.salaryRange}`;
    const riskPoints = [
      ...checkBlacklist(job.companyName, blacklist),
      ...detectKeywords(allText),
      ...analyzeSalary(job.salaryRange, job.workAddress, job.jobTitle),
      ...checkCustomRules(allText, customFilters),
    ];

    const hasCritical = riskPoints.some((p) => p.level === "critical");
    const riskScore = hasCritical ? 80 : riskPoints.length > 0 ? 50 : 10;
    const riskLevel =
      riskScore >= RISK_SCORE_THRESHOLD.HIGH_RISK
        ? "high_risk"
        : riskScore >= RISK_SCORE_THRESHOLD.SUSPICIOUS
          ? "suspicious"
          : "safe";

    return { riskScore, riskLevel, riskPoints, source: "local" };
  }
}
