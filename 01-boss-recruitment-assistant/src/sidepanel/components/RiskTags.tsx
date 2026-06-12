import React from "react";
import type { RiskPoint } from "@shared/types";

interface RiskTagsProps {
  riskPoints: RiskPoint[];
}

export const RiskTags: React.FC<RiskTagsProps> = ({ riskPoints }) => {
  if (riskPoints.length === 0) return null;

  return (
    <div className="px-4 py-3 border-b border-gray-800">
      <div className="text-sm font-medium mb-2">风险点</div>
      <div className="flex flex-col gap-1.5">
        {riskPoints.map((point, i) => (
          <div
            key={i}
            className={`flex items-center gap-1.5 px-2.5 py-1.5 rounded-md text-xs border-l-[3px] ${
              point.level === "critical"
                ? "bg-red-950/50 border-red-600 text-red-400"
                : "bg-yellow-950/50 border-yellow-600 text-yellow-400"
            }`}
          >
            <span>{point.level === "critical" ? "🔴" : "🟡"}</span>
            <span>{point.description}</span>
          </div>
        ))}
      </div>
    </div>
  );
};