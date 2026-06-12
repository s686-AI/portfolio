import { MESSAGE_TYPE } from "@shared/constants";
import { StorageManager } from "./storage";
import { RulesEngine } from "./rules-engine/engine";
import { MimoClient } from "./mimo/client";
import { MessageRouter } from "./message-router";
import { Heartbeat } from "./heartbeat";
import { validateChatContext } from "@shared/message-validator";
import { cleanText } from "@shared/utils";
import { eventBus } from "./event-bus";
import type { ChatContext } from "@shared/types";

const storage = new StorageManager();
const rulesEngine = new RulesEngine();
const mimoClient = new MimoClient(storage);
const messageRouter = new MessageRouter(storage, rulesEngine, mimoClient);
const heartbeat = new Heartbeat();

// Register message listener
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  messageRouter
    .handle(message, sender)
    .then(sendResponse)
    .catch((e) => {
      console.error("[Background] Handler error:", e);
      sendResponse({ error: String(e) });
    });
  return true; // Keep channel open for async response
});

// Port-based connection for long-running chat API calls
// Keeps service worker alive during MiMo API requests
chrome.runtime.onConnect.addListener((port) => {
  if (port.name !== "chat-reply") return;

  let disconnected = false;
  port.onDisconnect.addListener(() => { disconnected = true; });

  port.onMessage.addListener(async (msg) => {
    if (msg.type === "ping") return; // keepalive ping, ignore

    if (msg.type === MESSAGE_TYPE.CHAT_MESSAGE) {
      if (!validateChatContext(msg.payload)) {
        if (!disconnected) port.postMessage({ error: "Invalid chat context" });
        return;
      }

      const context: ChatContext = {
        ...msg.payload,
        messages: msg.payload.messages.map((m: { text: string }) => ({
          ...m,
          text: cleanText(m.text),
        })),
      };

      console.log("[Background] Port chat request, messages:", context.messages.length);
      try {
        const result = await mimoClient.generateReply(context);
        console.log("[Background] Port chat reply:", JSON.stringify(result));
        if (!disconnected) port.postMessage(result);
        // Also broadcast to side panel and other extension contexts
        eventBus.emitChatReply(result);
      } catch (e) {
        console.error("[Background] Port chat reply failed:", e);
        if (!disconnected) {
          port.postMessage({
            replies: { formal: "", concise: "", proactive: "" },
            contextSummary: "生成失败，请重试",
          });
        }
      }
    }
  });
});

// Open Side Panel when extension icon clicked
chrome.action.onClicked.addListener(async (tab) => {
  if (tab.id) {
    await chrome.sidePanel.open({ tabId: tab.id });
  }
});

// Start heartbeat
heartbeat.start();

console.log("[Boss招聘助手] Background service worker initialized");
