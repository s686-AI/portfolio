import { MESSAGE_TYPE } from "./constants";
import type { ExtensionMessage, JobData, ChatContext, ChatReplyResult } from "./types";

const VALID_SOURCES = ["content", "sidepanel", "background"] as const;
const VALID_TYPES = Object.values(MESSAGE_TYPE);
const JOB_DATA_REQUIRED_FIELDS: (keyof JobData)[] = [
  "jobId",
  "companyName",
  "jobTitle",
  "salaryRange",
  "workAddress",
  "jobDescription",
  "contactPerson",
  "jobLink",
  "extractedAt",
];

export function validateMessage(msg: unknown): msg is ExtensionMessage {
  if (!msg || typeof msg !== "object") return false;
  const m = msg as Record<string, unknown>;
  return (
    typeof m.type === "string" &&
    VALID_TYPES.includes(m.type as (typeof VALID_TYPES)[number]) &&
    m.payload !== undefined &&
    typeof m.source === "string" &&
    VALID_SOURCES.includes(m.source as (typeof VALID_SOURCES)[number]) &&
    typeof m.timestamp === "number"
  );
}

export function validateJobData(data: unknown): data is JobData {
  if (!data || typeof data !== "object") return false;
  const d = data as Record<string, unknown>;
  return JOB_DATA_REQUIRED_FIELDS.every(
    (field) =>
      field in d &&
      (typeof d[field] === "string" || (field === "extractedAt" && typeof d[field] === "number")),
  );
}

export function validateChatContext(data: unknown): data is ChatContext {
  if (!data || typeof data !== "object") return false;
  const d = data as Record<string, unknown>;
  return (
    Array.isArray(d.messages) &&
    d.messages.length > 0 &&
    typeof d.extractedAt === "number"
  );
}

export function validateChatReplyResult(data: unknown): data is ChatReplyResult {
  if (!data || typeof data !== "object") return false;
  const d = data as Record<string, unknown>;
  const replies = d.replies as Record<string, unknown> | undefined;
  return (
    !!replies &&
    typeof replies.formal === "string" &&
    typeof replies.concise === "string" &&
    typeof replies.proactive === "string" &&
    typeof d.contextSummary === "string"
  );
}
