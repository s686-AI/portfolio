import { MESSAGE_TYPE } from "@shared/constants";
import { DomObserver } from "./dom-observer";
import { ChatObserver, isOnChatPage } from "./chat-observer";
import { highlightJobCard } from "./dom-highlighter";
import type { JobData, ChatContext } from "@shared/types";

// Send job data to Background
function sendJobToBackground(job: JobData): void {
  chrome.runtime
    .sendMessage({
      type: MESSAGE_TYPE.JOB_DATA,
      payload: job,
      source: "content",
      timestamp: Date.now(),
    })
    .then((response) => {
      if (response?.result?.riskLevel === "high_risk") {
        highlightJobCard(job.jobId, "high_risk");
      } else if (response?.result?.riskLevel === "suspicious") {
        highlightJobCard(job.jobId, "suspicious");
      }
    })
    .catch((e) => {
      console.warn("[Content] Failed to send job data:", e);
    });
}

// Send chat context to Background for AI reply generation
// Uses port connection to keep service worker alive during long API calls
function sendChatContext(context: ChatContext): void {
  const port = chrome.runtime.connect({ name: "chat-reply" });

  let portAlive = true;
  const keepAlive = setInterval(() => {
    if (!portAlive) { clearInterval(keepAlive); return; }
    try { port.postMessage({ type: "ping" }); } catch { portAlive = false; clearInterval(keepAlive); }
  }, 5000);

  port.onMessage.addListener(() => {
    clearInterval(keepAlive);
    port.disconnect();
  });

  port.onDisconnect.addListener(() => {
    clearInterval(keepAlive);
  });

  port.postMessage({
    type: MESSAGE_TYPE.CHAT_MESSAGE,
    payload: context,
    source: "content",
    timestamp: Date.now(),
  });
}

// Listen for messages from Background
chrome.runtime.onMessage.addListener((message) => {
  if (message.type === MESSAGE_TYPE.HIGHLIGHT_JOB && message.payload) {
    highlightJobCard(message.payload.jobId, message.payload.riskLevel);
  }
});

// --- Observer lifecycle management for SPA navigation ---
let activeObserver: ChatObserver | DomObserver | null = null;
let currentUrl = location.href;

function startObserver(): void {
  if (isOnChatPage()) {
    const obs = new ChatObserver(sendChatContext);
    obs.start();
    activeObserver = obs;
  } else {
    const obs = new DomObserver(sendJobToBackground);
    obs.start();
    activeObserver = obs;
  }
  currentUrl = location.href;
}

function handleUrlChange(): void {
  if (location.href === currentUrl) return;
  activeObserver?.stop();
  activeObserver = null;
  currentUrl = location.href;
  setTimeout(() => startObserver(), 300);
}

// Intercept SPA navigation at content script level
const origPush = history.pushState;
const origReplace = history.replaceState;
history.pushState = function (...args) {
  origPush.apply(this, args);
  handleUrlChange();
};
history.replaceState = function (...args) {
  origReplace.apply(this, args);
  handleUrlChange();
};
window.addEventListener("popstate", handleUrlChange);

// Initial start
startObserver();
