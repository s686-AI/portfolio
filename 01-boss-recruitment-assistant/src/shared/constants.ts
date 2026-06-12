export const MESSAGE_TYPE = {
  JOB_DATA: "JOB_DATA",
  ANALYSIS_RESULT: "ANALYSIS_RESULT",
  HIGHLIGHT_JOB: "HIGHLIGHT_JOB",
  BOOKMARK_JOB: "BOOKMARK_JOB",
  BLACKLIST_COMPANY: "BLACKLIST_COMPANY",
  CLEAR_HISTORY: "CLEAR_HISTORY",
  GET_ALL_JOBS: "GET_ALL_JOBS",
  COPY_TEXT: "COPY_TEXT",
  UPDATE_CONFIG: "UPDATE_CONFIG",
  CHAT_MESSAGE: "CHAT_MESSAGE",
  CHAT_REPLY_SUGGESTION: "CHAT_REPLY_SUGGESTION",
  SEND_CHAT_REPLY: "SEND_CHAT_REPLY",
} as const;

export type MessageType = (typeof MESSAGE_TYPE)[keyof typeof MESSAGE_TYPE];

export const RISK_LEVEL = {
  SAFE: "safe",
  SUSPICIOUS: "suspicious",
  HIGH_RISK: "high_risk",
} as const;

export type RiskLevel = (typeof RISK_LEVEL)[keyof typeof RISK_LEVEL];

export const RISK_SCORE_THRESHOLD = {
  SUSPICIOUS: 40,
  HIGH_RISK: 70,
} as const;

export const STORAGE_KEY = {
  JOB_CACHE: "job_cache_",
  USER_CONFIG: "user_config",
  ENCRYPTED_API_KEY: "encrypted_api_key",
  JOB_HISTORY: "job_history",
  COMPANY_BLACKLIST: "company_blacklist",
  BOOKMARKED_JOBS: "bookmarked_jobs",
} as const;

export const CACHE_EXPIRY_DAYS = 7;

export const MIMO_DEFAULTS = {
  MAX_CONCURRENT: 2,
  MAX_PER_MINUTE: 10,
  RETRY_COUNT: 3,
  TIMEOUT_MS: 120000,
} as const;

export const DEBOUNCE_MS = 300;
export const CHAT_DEBOUNCE_MS = 500;
export const CHAT_CONTEXT_MAX_MESSAGES = 10;

export const HEARTBEAT_INTERVAL_MS = 25000;
