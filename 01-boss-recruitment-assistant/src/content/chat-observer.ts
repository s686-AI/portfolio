import type { ChatContext } from "@shared/types";
import { CHAT_DEBOUNCE_MS, CHAT_CONTEXT_MAX_MESSAGES } from "@shared/constants";
import { extractMessages, extractRecruiterName, findMessageContainer } from "./chat-extractor";

export class ChatObserver {
  private observer: MutationObserver | null = null;
  private debounceTimer: ReturnType<typeof setTimeout> | null = null;
  private seenTexts: Set<string> = new Set();
  private callback: (context: ChatContext) => void;
  private lastMessageText = "";

  constructor(callback: (context: ChatContext) => void) {
    this.callback = callback;
  }

  start(): void {
    if (this.observer) return;
    this.observeChatMessages();
  }

  stop(): void {
    if (this.observer) {
      this.observer.disconnect();
      this.observer = null;
    }
    if (this.debounceTimer) {
      clearTimeout(this.debounceTimer);
      this.debounceTimer = null;
    }
    this.seenTexts.clear();
    this.lastMessageText = "";
  }

  private observeChatMessages(): void {
    const container = findMessageContainer();
    if (!container) {
      setTimeout(() => this.observeChatMessages(), 1000);
      return;
    }

    this.observer = new MutationObserver(() => {
      this.debouncedScan();
    });

    this.observer.observe(container, { childList: true, subtree: true });

    // Initial scan
    this.scanNewMessages();
  }

  private debouncedScan(): void {
    if (this.debounceTimer) clearTimeout(this.debounceTimer);
    this.debounceTimer = setTimeout(() => this.scanNewMessages(), CHAT_DEBOUNCE_MS);
  }

  private scanNewMessages(): void {
    const messages = extractMessages();
    if (messages.length === 0) return;

    // Check if there are new recruiter messages
    const recruiterMessages = messages.filter((m) => m.sender === "recruiter");
    if (recruiterMessages.length === 0) return;

    const latestMessage = recruiterMessages[recruiterMessages.length - 1];
    if (latestMessage.text === this.lastMessageText) return;

    this.lastMessageText = latestMessage.text;

    // Build context with last N messages
    const contextMessages = messages.slice(-CHAT_CONTEXT_MAX_MESSAGES);
    const recruiterName = extractRecruiterName();

    // Extract job title and company from page if available
    const jobTitle = this.extractJobTitle();
    const companyName = this.extractCompanyName();

    const context: ChatContext = {
      messages: contextMessages,
      recruiterName,
      jobTitle,
      companyName,
      extractedAt: Date.now(),
    };

    this.callback(context);
  }

  private extractJobTitle(): string {
    // Try to find job title from chat page header or sidebar
    const selectors = [
      "[class*='job-title']",
      "[class*='job-name']",
      ".job-title",
    ];
    for (const sel of selectors) {
      const el = document.querySelector(sel);
      if (el?.textContent) return el.textContent.trim();
    }
    return "";
  }

  private extractCompanyName(): string {
    const selectors = [
      "[class*='company-name']",
      "[class*='company'] .name",
      ".company-name",
    ];
    for (const sel of selectors) {
      const el = document.querySelector(sel);
      if (el?.textContent) return el.textContent.trim();
    }
    return "";
  }

}

export function isOnChatPage(): boolean {
  return window.location.pathname.includes("/chat");
}
