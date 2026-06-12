import { MESSAGE_TYPE } from "@shared/constants";
import type { JobAnalysisCache, ChatReplyResult } from "@shared/types";

type Listener = (data: JobAnalysisCache) => void;

class EventBus {
  private listeners: Set<Listener> = new Set();

  subscribe(listener: Listener): () => void {
    this.listeners.add(listener);
    return () => this.listeners.delete(listener);
  }

  emit(data: JobAnalysisCache): void {
    for (const listener of this.listeners) {
      try {
        listener(data);
      } catch (e) {
        console.error("[EventBus] listener error:", e);
      }
    }

    chrome.runtime
      .sendMessage({ type: MESSAGE_TYPE.ANALYSIS_RESULT, payload: data, source: "background", timestamp: Date.now() })
      .catch(() => {});
  }

  emitChatReply(result: ChatReplyResult): void {
    chrome.runtime
      .sendMessage({ type: MESSAGE_TYPE.CHAT_REPLY_SUGGESTION, payload: result, source: "background", timestamp: Date.now() })
      .catch(() => {});
  }
}

export const eventBus = new EventBus();
