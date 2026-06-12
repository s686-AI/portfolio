import type { ReplyTemplates } from "@shared/types";
import { findInputElement, injectText } from "./chat-extractor";

const PANEL_ID = "boss-assistant-reply-panel";

export class ChatReplyUI {
  private host: HTMLDivElement | null = null;
  private shadow: ShadowRoot | null = null;

  showSuggestions(replies: ReplyTemplates): void {
    this.destroy();

    this.host = document.createElement("div");
    this.host.id = PANEL_ID;
    this.host.style.cssText = "all:initial; position:fixed; bottom:80px; right:20px; z-index:999999;";

    this.shadow = this.host.attachShadow({ mode: "closed" });
    this.shadow.innerHTML = this.buildHTML(replies);

    document.body.appendChild(this.host);

    // Bind click handlers
    this.shadow.querySelectorAll("[data-reply]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const text = btn.getAttribute("data-reply") || "";
        if (!text) return;

        const tryInject = (retries: number): void => {
          const input = findInputElement();
          if (input) {
            injectText(input, text);
            this.showCopied();
            setTimeout(() => this.destroy(), 1000);
          } else if (retries > 0) {
            setTimeout(() => tryInject(retries - 1), 300);
          } else {
            this.showInjectionError();
          }
        };

        tryInject(3);
      });
    });

    // Close button
    this.shadow.querySelector("[data-close]")?.addEventListener("click", () => this.destroy());
  }

  private showCopied(): void {
    if (!this.shadow) return;
    const indicator = this.shadow.querySelector(".copied");
    if (indicator) {
      (indicator as HTMLElement).style.display = "block";
    }
  }

  private showInjectionError(): void {
    if (!this.shadow) return;
    const indicator = this.shadow.querySelector(".copied") as HTMLElement | null;
    if (indicator) {
      indicator.style.display = "block";
      indicator.style.color = "#f87171";
      indicator.textContent = "未找到输入框，请手动复制";
    }
  }

  private buildHTML(replies: ReplyTemplates): string {
    const buttons = [
      { label: "稳重版", text: replies.formal },
      { label: "简洁版", text: replies.concise },
      { label: "主动深挖", text: replies.proactive },
    ]
      .filter((b) => b.text)
      .map(
        (b) => `
        <button data-reply="${this.escapeHtml(b.text)}" title="${this.escapeHtml(b.text)}"
          style="flex:1; min-width:0; padding:8px 10px; border:1px solid #3a3f4b; border-radius:6px;
          background:#2a2e39; color:#e0e0e0; cursor:pointer; font-size:12px; text-align:left;
          transition:background 0.15s; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">
          <div style="font-weight:600; font-size:11px; color:#8b95a5; margin-bottom:4px;">${b.label}</div>
          <div style="overflow:hidden; text-overflow:ellipsis; white-space:nowrap; max-height:36px;">${this.escapeHtml(b.text.substring(0, 60))}...</div>
        </button>
      `,
      )
      .join("");

    return `
      <style>
        :host { all: initial; display: block; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }
        button:hover { background: #3a3f4b !important; }
        .copied { display: none; }
      </style>
      <div style="background:#1e2129; border:2px solid #4ade80; border-radius:8px; padding:12px 14px; box-shadow:0 4px 20px rgba(0,0,0,0.5);">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
          <span style="font-size:12px; font-weight:600; color:#8b95a5;">AI 回复建议</span>
          <div style="display:flex; gap:8px; align-items:center;">
            <span class="copied" style="font-size:11px; color:#4ade80;">已复制到输入框</span>
            <button data-close style="background:none; border:none; color:#8b95a5; cursor:pointer; font-size:14px; padding:0 4px;">✕</button>
          </div>
        </div>
        <div style="display:flex; gap:8px;">${buttons}</div>
      </div>
    `;
  }

  private escapeHtml(text: string): string {
    return text
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#039;")
      .replace(/\n/g, " ");
  }

  destroy(): void {
    if (this.host?.parentNode) {
      this.host.parentNode.removeChild(this.host);
    }
    this.host = null;
    this.shadow = null;
  }
}
