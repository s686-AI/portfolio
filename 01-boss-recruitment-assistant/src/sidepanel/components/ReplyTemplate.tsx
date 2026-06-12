import React, { useState } from "react";
import type { ReplyTemplates } from "@shared/types";

interface ReplyTemplateProps {
  templates: ReplyTemplates;
}

const toneLabels = { formal: "稳重版", concise: "简洁版", proactive: "主动深挖版" };

export const ReplyTemplate: React.FC<ReplyTemplateProps> = ({ templates }) => {
  const [activeTone, setActiveTone] = useState<keyof ReplyTemplates>("formal");
  const [copied, setCopied] = useState(false);

  const copyText = () => {
    navigator.clipboard.writeText(templates[activeTone]);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };

  const cycleTone = () => {
    const tones: (keyof ReplyTemplates)[] = ["formal", "concise", "proactive"];
    const idx = tones.indexOf(activeTone);
    setActiveTone(tones[(idx + 1) % tones.length]);
  };

  return (
    <div className="px-4 py-3">
      <div className="flex justify-between items-center mb-2">
        <span className="text-sm font-medium">回复建议</span>
        <div className="flex gap-1">
          <button
            onClick={copyText}
            className="bg-green-700 text-white text-[11px] px-2 py-1 rounded hover:bg-green-600"
          >
            {copied ? "已复制 ✓" : "复制"}
          </button>
          <button
            onClick={cycleTone}
            className="bg-gray-800 text-orange-400 text-[11px] px-2 py-1 rounded hover:bg-gray-700"
          >
            🔄 换语气
          </button>
        </div>
      </div>
      <div className="flex gap-1 mb-2">
        {(Object.keys(toneLabels) as (keyof ReplyTemplates)[]).map((tone) => (
          <button
            key={tone}
            onClick={() => setActiveTone(tone)}
            className={`text-[10px] px-2 py-0.5 rounded ${
              activeTone === tone ? "bg-blue-600 text-white" : "bg-gray-800 text-gray-500"
            }`}
          >
            {toneLabels[tone]}
          </button>
        ))}
      </div>
      <div className="bg-gray-900 border border-gray-800 rounded-md p-2.5">
        <div className="text-gray-500 text-[10px] mb-1.5">初次打招呼</div>
        <div className="text-xs leading-relaxed">{templates[activeTone]}</div>
      </div>
    </div>
  );
};