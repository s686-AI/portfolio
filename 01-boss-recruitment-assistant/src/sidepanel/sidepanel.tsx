import { useEffect, useState } from "react";
import ReactDOM from "react-dom/client";
import { MESSAGE_TYPE } from "@shared/constants";
import type { JobData, JobAnalysisCache, MimoAnalysisResult, ChatReplyResult, ReplyTemplates } from "@shared/types";
import { EmptyState } from "./components/EmptyState";
import { JobCard } from "./components/JobCard";
import { RiskScore } from "./components/RiskScore";
import { RiskTags } from "./components/RiskTags";
import { QuestionList } from "./components/QuestionList";
import { ReplyTemplate } from "./components/ReplyTemplate";
import { JobHistory } from "./components/JobHistory";
import { SettingsPanel } from "./components/SettingsPanel";
import "./sidepanel.css";

type ViewState = "no_page" | "loading" | "result" | "network_error" | "settings";

function App() {
  const [viewState, setViewState] = useState<ViewState>("no_page");
  const [currentJob, setCurrentJob] = useState<JobData | null>(null);
  const [currentResult, setCurrentResult] = useState<JobAnalysisCache | null>(null);
  const [allJobs, setAllJobs] = useState<JobAnalysisCache[]>([]);
  const [bookmarked, setBookmarked] = useState(false);
  const [showSettings, setShowSettings] = useState(false);
  const [chatReplies, setChatReplies] = useState<ReplyTemplates | null>(null);

  // Load all history on mount
  useEffect(() => {
    chrome.runtime
      .sendMessage({ type: MESSAGE_TYPE.GET_ALL_JOBS, payload: null, source: "sidepanel", timestamp: Date.now() })
      .then((jobs: JobAnalysisCache[]) => {
        if (Array.isArray(jobs)) setAllJobs(jobs);
      })
      .catch(() => {});

    // Listen for real-time analysis results
    const listener = (message: { type: string; payload: unknown }) => {
      if (message.type === MESSAGE_TYPE.ANALYSIS_RESULT) {
        const result = message.payload as JobAnalysisCache;
        setCurrentJob(result.jobData);
        setCurrentResult(result);
        setViewState("result");
        setAllJobs((prev) => {
          const idx = prev.findIndex((j) => j.jobId === result.jobId);
          if (idx >= 0) {
            const updated = [...prev];
            updated[idx] = result;
            return updated;
          }
          return [result, ...prev];
        });
      }
      if (message.type === MESSAGE_TYPE.CHAT_REPLY_SUGGESTION) {
        const payload = message.payload as ChatReplyResult;
        if (payload?.replies) {
          setChatReplies(payload.replies);
        }
      }
    };
    chrome.runtime.onMessage.addListener(listener);
    return () => chrome.runtime.onMessage.removeListener(listener);
  }, []);

  const handleBookmark = () => {
    if (!currentJob) return;
    chrome.runtime
      .sendMessage({ type: MESSAGE_TYPE.BOOKMARK_JOB, payload: currentJob.jobId, source: "sidepanel", timestamp: Date.now() })
      .then((r: { bookmarked?: boolean }) => {
        if (r?.bookmarked !== undefined) setBookmarked(r.bookmarked);
      });
  };

  const handleBlacklist = () => {
    if (!currentJob) return;
    chrome.runtime.sendMessage({
      type: MESSAGE_TYPE.BLACKLIST_COMPANY,
      payload: currentJob.companyName,
      source: "sidepanel",
      timestamp: Date.now(),
    });
  };

  const handleClearHistory = () => {
    chrome.runtime.sendMessage({
      type: MESSAGE_TYPE.CLEAR_HISTORY,
      payload: null,
      source: "sidepanel",
      timestamp: Date.now(),
    });
    setAllJobs([]);
  };

  const handleSelectHistory = (job: JobAnalysisCache) => {
    setCurrentJob(job.jobData);
    setCurrentResult(job);
    setViewState("result");
  };

  // Render settings panel
  if (showSettings) {
    return (
      <div>
        <Header onSettings={() => setShowSettings(false)} />
        <SettingsPanel onClose={() => setShowSettings(false)} />
      </div>
    );
  }

  // Render based on state
  if (viewState === "no_page") {
    return (
      <div>
        <Header onSettings={() => setShowSettings(true)} />
        {chatReplies && <ReplyTemplate templates={chatReplies} />}
        <EmptyState
          icon="🔍"
          title="请打开 Boss 直聘岗位页面"
          description="打开岗位列表或详情页后，助手将自动采集信息并分析"
        />
      </div>
    );
  }

  if (viewState === "loading") {
    return (
      <div>
        <Header onSettings={() => setShowSettings(true)} />
        <EmptyState icon="⏳" title="分析中..." description="正在分析岗位信息，请稍候" />
      </div>
    );
  }

  if (viewState === "network_error") {
    return (
      <div>
        <Header onSettings={() => setShowSettings(true)} />
        <EmptyState
          icon="📡"
          title="网络异常"
          description="仅展示本地规则风险检测结果，联网后自动生成智能提问和回复"
        />
      </div>
    );
  }

  // viewState === "result"
  const result = currentResult!;
  const riskLevel = result.result.riskLevel === "high" ? "high_risk" : result.result.riskLevel;

  return (
    <div>
      <Header onSettings={() => setShowSettings(true)} />
      {currentJob && (
        <JobCard
          job={currentJob}
          bookmarked={bookmarked}
          onBookmark={handleBookmark}
          onBlacklist={handleBlacklist}
        />
      )}
      <RiskScore score={result.result.riskScore} level={riskLevel} />
      <RiskTags riskPoints={result.result.riskPoints} />
      {"questions" in result.result && <QuestionList questions={(result.result as MimoAnalysisResult).questions} />}
      <ReplyTemplate templates={chatReplies || ("replyTemplates" in result.result ? (result.result as MimoAnalysisResult).replyTemplates : { formal: "", concise: "", proactive: "" })} />
      <JobHistory jobs={allJobs} onSelect={handleSelectHistory} onClear={handleClearHistory} />
    </div>
  );
}

function Header({ onSettings }: { onSettings: () => void }) {
  return (
    <div className="bg-gray-900 px-4 py-3 flex justify-between items-center border-b border-gray-800">
      <span className="font-medium text-sm">Boss招聘助手</span>
      <div className="flex gap-1.5">
        <button onClick={onSettings} className="bg-gray-800 text-gray-500 text-[11px] px-2 py-1 rounded hover:bg-gray-700">⚙ 设置</button>
      </div>
    </div>
  );
}

const root = ReactDOM.createRoot(document.getElementById("root")!);
root.render(<App />);