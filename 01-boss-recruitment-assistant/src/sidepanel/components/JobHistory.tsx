import React from "react";
import type { JobAnalysisCache } from "@shared/types";

interface JobHistoryProps {
  jobs: JobAnalysisCache[];
  onSelect: (job: JobAnalysisCache) => void;
  onClear: () => void;
}

const riskLevelConfig = {
  safe: { label: "✓ 安全", color: "bg-green-950 text-green-400", borderColor: "border-l-green-600" },
  suspicious: { label: "? 存疑", color: "bg-yellow-950 text-yellow-400", borderColor: "border-l-yellow-600" },
  high_risk: { label: "⚠ 高危", color: "bg-red-950 text-red-400", borderColor: "border-l-red-600" },
};

export const JobHistory: React.FC<JobHistoryProps> = ({ jobs, onSelect, onClear }) => {
  if (jobs.length === 0) {
    return (
      <div className="px-4 py-3 border-t border-gray-800">
        <div className="text-center text-gray-500 text-xs py-4">
          <span className="text-2xl block mb-2">📭</span>
          暂无已分析岗位，浏览岗位后自动记录
        </div>
      </div>
    );
  }

  return (
    <div className="px-4 py-3 border-t border-gray-800">
      <div className="flex justify-between items-center mb-2">
        <span className="text-sm font-medium">已分析岗位 ({jobs.length})</span>
        <button onClick={onClear} className="text-gray-500 text-[10px] hover:text-gray-400">
          清空记录
        </button>
      </div>
      <div className="flex flex-col gap-1">
        {jobs.map((job) => {
          const level = job.result.riskLevel;
          const config = riskLevelConfig[level === "high" ? "high_risk" : level] || riskLevelConfig.safe;
          return (
            <div
              key={job.jobId}
              onClick={() => onSelect(job)}
              className={`flex justify-between items-center px-2.5 py-2 bg-gray-900 rounded-md cursor-pointer hover:bg-gray-800 border-l-[3px] ${config.borderColor}`}
            >
              <div>
                <div className="text-xs">{job.jobData.jobTitle}</div>
                <div className="text-gray-500 text-[10px]">
                  {job.jobData.companyName} · {job.jobData.salaryRange}
                </div>
              </div>
              <span className={`${config.color} text-[10px] px-2 py-0.5 rounded-full`}>
                {config.label}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
};