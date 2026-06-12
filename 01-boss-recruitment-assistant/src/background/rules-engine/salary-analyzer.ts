import type { RiskPoint } from "@shared/types";

// Static salary reference data (v1) — city + job category → typical range [min, max] in K
const SALARY_REFERENCE: Record<string, Record<string, [number, number]>> = {
  北京: {
    前端: [15, 35],
    后端: [18, 40],
    产品: [15, 30],
    设计: [12, 25],
    default: [10, 30],
  },
  上海: {
    前端: [15, 35],
    后端: [18, 38],
    产品: [15, 28],
    设计: [12, 25],
    default: [10, 28],
  },
  深圳: {
    前端: [15, 35],
    后端: [18, 38],
    产品: [14, 28],
    设计: [12, 24],
    default: [10, 28],
  },
  广州: {
    前端: [12, 28],
    后端: [14, 32],
    产品: [12, 25],
    设计: [10, 22],
    default: [8, 25],
  },
  default: {
    default: [8, 25],
  },
};

function parseSalary(salaryRange: string): [number, number] | null {
  const match = salaryRange.match(/(\d+)[-.](\d+)\s*[kK万]/);
  if (!match) return null;
  let min = parseInt(match[1], 10);
  let max = parseInt(match[2], 10);
  if (salaryRange.includes("万")) {
    min *= 10;
    max *= 10;
  }
  return [min, max];
}

function getCityFromAddress(address: string): string {
  const cities = ["北京", "上海", "深圳", "广州", "杭州", "成都", "武汉", "南京"];
  for (const city of cities) {
    if (address.includes(city)) return city;
  }
  return "default";
}

function getJobCategory(title: string): string {
  if (/前端|frontend/i.test(title)) return "前端";
  if (/后端|backend|java|python|go/i.test(title)) return "后端";
  if (/产品|product/i.test(title)) return "产品";
  if (/设计|design|ui/i.test(title)) return "设计";
  return "default";
}

export function analyzeSalary(salaryRange: string, address: string, title: string): RiskPoint[] {
  const points: RiskPoint[] = [];
  const parsed = parseSalary(salaryRange);
  if (!parsed) return points;

  const city = getCityFromAddress(address);
  const category = getJobCategory(title);
  const cityData = SALARY_REFERENCE[city] || SALARY_REFERENCE.default;
  const [refMin, refMax] = cityData[category] || cityData.default;

  const [offerMin, offerMax] = parsed;
  const offerAvg = (offerMin + offerMax) / 2;
  const refAvg = (refMin + refMax) / 2;

  if (offerAvg > refAvg * 2) {
    points.push({
      level: "critical",
      description: `薪资虚标，远高于同城市同岗市场均价（同岗均薪${refMin}-${refMax}K）`,
    });
  } else if (offerAvg > refAvg * 1.5) {
    points.push({
      level: "warning",
      description: `薪资偏高，建议核实实际薪资结构（同岗均薪${refMin}-${refMax}K）`,
    });
  }

  return points;
}
