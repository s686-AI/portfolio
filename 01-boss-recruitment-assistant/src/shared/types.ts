import type { RiskLevel, MessageType } from "./constants";

export interface JobData {
  jobId: string;
  companyName: string;
  jobTitle: string;
  salaryRange: string;
  workAddress: string;
  jobDescription: string;
  contactPerson: string;
  jobLink: string;
  extractedAt: number;
}

export interface RiskPoint {
  level: "critical" | "warning";
  description: string;
}

export interface Questions {
  scamAvoidance: string[];
  jobSpecific: string[];
  benefits: string[];
}

export interface ReplyTemplates {
  formal: string;
  concise: string;
  proactive: string;
}

export interface MimoAnalysisResult {
  riskScore: number;
  riskLevel: "safe" | "suspicious" | "high";
  riskPoints: RiskPoint[];
  questions: Questions;
  replyTemplates: ReplyTemplates;
}

export interface LocalRiskResult {
  riskScore: number;
  riskLevel: RiskLevel;
  riskPoints: RiskPoint[];
  source: "local";
}

export interface JobAnalysisCache {
  jobId: string;
  jobData: JobData;
  result: MimoAnalysisResult | LocalRiskResult;
  analyzedAt: number;
  expiresAt: number;
}

export interface UserConfig {
  mimoApiEndpoint: string;
  salaryExpectation?: { city: string; min: number; max: number };
  customFilters?: string[];
}

export interface ExtensionMessage {
  type: MessageType;
  payload: unknown;
  source: "content" | "sidepanel" | "background";
  timestamp: number;
}

export interface ChatMessage {
  id: string;
  sender: "user" | "recruiter";
  text: string;
  timestamp: number;
}

export interface ChatContext {
  messages: ChatMessage[];
  recruiterName: string;
  jobTitle: string;
  companyName: string;
  extractedAt: number;
}

export interface ChatReplyResult {
  replies: ReplyTemplates;
  contextSummary: string;
}
