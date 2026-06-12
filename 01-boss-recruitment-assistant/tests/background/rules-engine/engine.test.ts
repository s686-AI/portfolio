import { describe, it, expect } from "vitest";
import { RulesEngine } from "../../../src/background/rules-engine/engine";
import type { JobData } from "@shared/types";

function makeJob(overrides: Partial<JobData> = {}): JobData {
  return {
    jobId: "1",
    companyName: "NormalCo",
    jobTitle: "前端工程师",
    salaryRange: "15-25K",
    workAddress: "北京朝阳",
    jobDescription: "负责前端开发，要求React经验",
    contactPerson: "张女士",
    jobLink: "https://zhipin.com/job/1",
    extractedAt: Date.now(),
    ...overrides,
  };
}

describe("RulesEngine", () => {
  const engine = new RulesEngine();

  it("flags blacklisted company as high risk", () => {
    const result = engine.analyze(makeJob({ companyName: "黑心培训贷公司" }), ["黑心培训贷公司"]);
    expect(result.riskLevel).toBe("high_risk");
    expect(result.riskPoints.some((p) => p.description.includes("黑名单"))).toBe(true);
  });

  it("flags training loan keywords as high risk", () => {
    const result = engine.analyze(makeJob({ jobDescription: "零基础培训，先学后付，包就业" }), []);
    expect(result.riskLevel).toBe("high_risk");
    expect(result.riskPoints.some((p) => p.level === "critical")).toBe(true);
  });

  it("flags salary far above market as suspicious", () => {
    const result = engine.analyze(makeJob({ salaryRange: "80-120K" }), []);
    expect(result.riskScore).toBeGreaterThanOrEqual(40);
  });

  it("flags vague job description as suspicious", () => {
    const result = engine.analyze(makeJob({ jobDescription: "工作轻松，待遇好" }), []);
    expect(result.riskPoints.length).toBeGreaterThan(0);
  });

  it("returns safe for normal job", () => {
    const result = engine.analyze(makeJob(), []);
    expect(result.riskLevel).toBe("safe");
  });

  it("flags agency/outsourcing keywords", () => {
    const result = engine.analyze(makeJob({ jobDescription: "人力外包派遣岗位" }), []);
    expect(result.riskLevel).toBe("suspicious");
  });
});
