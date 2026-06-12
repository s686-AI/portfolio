import React from "react";
import type { JobData } from "@shared/types";

interface JobCardProps {
  job: JobData;
  bookmarked: boolean;
  onBookmark: () => void;
  onBlacklist: () => void;
}

export const JobCard: React.FC<JobCardProps> = ({ job, bookmarked, onBookmark, onBlacklist }) => (
  <div className="px-4 py-3 border-b border-gray-800">
    <div className="flex justify-between items-start">
      <div>
        <div className="text-gray-500 text-[11px] mb-1">当前浏览岗位</div>
        <div className="text-sm font-medium">{job.jobTitle}</div>
        <div className="text-gray-500 text-xs mt-0.5">
          {job.companyName} · {job.salaryRange} · {job.workAddress}
        </div>
      </div>
      <div className="flex gap-1">
        <button
          onClick={onBookmark}
          className="bg-gray-800 text-orange-400 text-[11px] px-2 py-1 rounded hover:bg-gray-700"
        >
          {bookmarked ? "⭐ 已收藏" : "☆ 收藏"}
        </button>
        <button
          onClick={onBlacklist}
          className="bg-gray-800 text-red-400 text-[11px] px-2 py-1 rounded hover:bg-gray-700"
        >
          🚫 拉黑
        </button>
      </div>
    </div>
  </div>
);