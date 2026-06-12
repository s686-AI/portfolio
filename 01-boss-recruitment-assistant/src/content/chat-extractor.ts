import type { ChatMessage } from "@shared/types";
import { generateId } from "@shared/utils";
import { cleanJobText } from "./text-cleaner";

const SELECTORS = {
  CHAT_CONTAINER: [
    ".chat-conversation",
    "[class*='chat-conversation']",
    "[class*='message-list']",
    ".chat-message-list",
  ],
  MESSAGE_ITEM: [
    ".chat-item",
    "[class*='chat-item']",
    "[class*='message-item']",
    ".message-content-wrapper",
  ],
  MESSAGE_TEXT: [
    ".chat-content",
    "[class*='chat-content']",
    "[class*='message-text']",
    ".text-content",
  ],
  RECRUITER_HEADER: [
    ".chat-title .name",
    "[class*='recruiter-name']",
    "[class*='chat-header'] .name",
    "[class*='header-name']",
  ],
  INPUT_BOX: [
    "[class*='chat-input'] [contenteditable='true']",
    ".chat-input-area [contenteditable='true']",
    "#chat-input",
    "[contenteditable='true'][class*='input']",
    "[contenteditable='true']",
  ],
} as const;

function queryFirst(selectors: readonly string[]): Element | null {
  for (const sel of selectors) {
    const el = document.querySelector(sel);
    if (el) return el;
  }
  return null;
}


export function findMessageContainer(): Element | null {
  // Prefer the container near the input box (main chat area, not sidebar)
  const inputEl = findInputElement();
  if (inputEl) {
    for (const sel of SELECTORS.CHAT_CONTAINER) {
      const el = inputEl.closest(sel) || inputEl.parentElement?.closest(sel);
      if (el) return el;
    }
  }
  return queryFirst(SELECTORS.CHAT_CONTAINER);
}

export function isUserMessage(element: Element): boolean {
  const classList = element.classList;
  const className = element.className || "";

  // Check for self/mine/right indicators
  if (
    classList.contains("self") ||
    classList.contains("mine") ||
    classList.contains("right") ||
    className.includes("self") ||
    className.includes("mine") ||
    className.includes("right")
  ) {
    return true;
  }

  // Check parent for alignment hints
  const parent = element.closest("[class*='self'], [class*='mine'], [class*='right']");
  if (parent) return true;

  return false;
}

export function extractMessages(): ChatMessage[] {
  // Scope to the main chat area only (the container that holds the input box)
  // to avoid picking up messages from the sidebar conversation list
  const inputEl = findInputElement();
  const chatArea = inputEl?.closest("[class*='chat-conversation'], [class*='message-list'], [class*='chat-container'], [class*='chat-box'], [class*='im-chat']");

  const items = chatArea
    ? chatArea.querySelectorAll(SELECTORS.MESSAGE_ITEM.join(", "))
    : document.querySelectorAll(SELECTORS.MESSAGE_ITEM.join(", "));

  const messages: ChatMessage[] = [];

  for (const item of items) {
    const textEl = item.querySelector(SELECTORS.MESSAGE_TEXT.join(", "));
    const rawText = textEl ? textEl.textContent || "" : item.textContent || "";
    const text = cleanJobText(rawText);

    if (!text) continue;

    messages.push({
      id: generateId(),
      sender: isUserMessage(item) ? "user" : "recruiter",
      text,
      timestamp: Date.now(),
    });
  }

  return messages;
}

export function extractRecruiterName(): string {
  const el = queryFirst(SELECTORS.RECRUITER_HEADER);
  return el ? cleanJobText(el.textContent || "") : "";
}

export function findInputElement(): HTMLElement | null {
  return queryFirst(SELECTORS.INPUT_BOX) as HTMLElement | null;
}

export function injectText(element: HTMLElement, text: string): void {
  element.focus();

  const tag = element.tagName.toLowerCase();

  // For <input> or <textarea>: use native value setter to bypass React/Vue interception
  if (tag === "input" || tag === "textarea") {
    const proto = tag === "input" ? HTMLInputElement.prototype : HTMLTextAreaElement.prototype;
    const nativeSetter = Object.getOwnPropertyDescriptor(proto, "value")?.set;
    if (nativeSetter) {
      nativeSetter.call(element, text);
    } else {
      (element as HTMLInputElement | HTMLTextAreaElement).value = text;
    }
    element.dispatchEvent(new Event("input", { bubbles: true }));
    element.dispatchEvent(new Event("change", { bubbles: true }));
    return;
  }

  // For contenteditable: use execCommand with fallback to Selection/Range API
  const sel = window.getSelection();
  if (sel) {
    sel.selectAllChildren(element);
    sel.deleteFromDocument();
  }

  if (!document.execCommand("insertText", false, text)) {
    // Fallback: insert via Range API
    if (sel && sel.rangeCount > 0) {
      const range = sel.getRangeAt(0);
      range.deleteContents();
      range.insertNode(document.createTextNode(text));
      range.collapse(false);
      sel.removeAllRanges();
      sel.addRange(range);
    } else {
      element.textContent = text;
    }
  }

  element.dispatchEvent(new Event("input", { bubbles: true }));
  element.dispatchEvent(new Event("change", { bubbles: true }));
}
