import React, { useState } from "react";
import type { Questions } from "@shared/types";

interface QuestionListProps {
  questions: Questions;
}

const categoryLabels = {
  scamAvoidance: { label: "防坑避雷", color: "bg-red-950 text-red-400" },
  jobSpecific: { label: "岗位专属", color: "bg-blue-950 text-blue-400" },
  benefits: { label: "福利通用", color: "bg-green-950 text-green-400" },
};

export const QuestionList: React.FC<QuestionListProps> = ({ questions }) => {
  const [copied, setCopied] = useState<string | null>(null);

  const allQuestions = (Object.entries(questions) as [keyof Questions, string[]][]).flatMap(([key, items]) =>
    items.map((q: string) => ({ category: key, text: q }))
  );

  const copyText = (text: string) => {
    navigator.clipboard.writeText(text);
    setCopied(text);
    setTimeout(() => setCopied(null), 1500);
  };

  const copyAll = () => {
    const text = allQuestions.map((q) => q.text).join("\n");
    navigator.clipboard.writeText(text);
    setCopied("all");
    setTimeout(() => setCopied(null), 1500);
  };

  return (
    <div className="px-4 py-3 border-b border-gray-800">
      <div className="flex justify-between items-center mb-2">
        <span className="text-sm font-medium">建议提问</span>
        <button
          onClick={copyAll}
          className="bg-gray-800 text-blue-400 text-[11px] px-2 py-1 rounded hover:bg-gray-700"
        >
          {copied === "all" ? "已复制 ✓" : "全部复制"}
        </button>
      </div>
      <div className="text-[10px] text-gray-500 mb-2">
        💡 由 MiMo 根据当前岗位技术栈自动生成，每个岗位内容不同
      </div>
      <div className="flex flex-col gap-1.5">
        {allQuestions.map((q, i) => (
          <div
            key={i}
            className="bg-gray-900 border border-gray-800 rounded-md px-2.5 py-2 cursor-pointer hover:border-blue-600"
            onClick={() => copyText(q.text)}
          >
            <div className="flex justify-between items-center mb-1">
              <span className={`${categoryLabels[q.category].color} text-[10px] px-1.5 py-0.5 rounded`}>
                {categoryLabels[q.category].label}
              </span>
              <span className="text-blue-400 text-[10px]">
                {copied === q.text ? "已复制 ✓" : "复制"}
              </span>
            </div>
            <div className="text-xs">{q.text}</div>
          </div>
        ))}
      </div>
    </div>
  );
};