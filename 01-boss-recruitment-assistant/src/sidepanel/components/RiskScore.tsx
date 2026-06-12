import React from "react";
import type { RiskLevel } from "@shared/constants";

interface RiskScoreProps {
  score: number;
  level: RiskLevel;
}

const levelConfig = {
  safe: { label: "安全", color: "bg-green-600" },
  suspicious: { label: "存疑", color: "bg-yellow-600" },
  high_risk: { label: "高危", color: "bg-red-600" },
};

export const RiskScore: React.FC<RiskScoreProps> = ({ score, level }) => {
  const config = levelConfig[level];
  const icon = level === "high_risk" ? "⚠" : level === "suspicious" ? "?" : "✓";

  return (
    <div className="px-4 py-3 border-b border-gray-800">
      <div className="flex justify-between items-center mb-2">
        <span className="text-sm font-medium">风险评分</span>
        <span className={`${config.color} text-white text-xs px-3 py-1 rounded-full font-medium`}>
          {icon} {config.label} {score}分
        </span>
      </div>
      <div className="bg-gray-800 rounded-md h-2.5 overflow-hidden relative">
        <div
          className="h-full rounded-md transition-all"
          style={{
            width: `${score}%`,
            background: `linear-gradient(90deg, var(--accent-yellow), var(--accent-red))`,
          }}
        />
        <div
          className="absolute -top-0.5 w-1 h-3.5 bg-white rounded-sm"
          style={{ left: `${score}%`, transform: "translateX(-50%)" }}
        />
      </div>
      <div className="flex justify-between mt-1">
        <span className="text-green-600 text-[10px]">安全</span>
        <span className="text-yellow-600 text-[10px]">存疑</span>
        <span className="text-red-600 text-[10px]">高危</span>
      </div>
    </div>
  );
};