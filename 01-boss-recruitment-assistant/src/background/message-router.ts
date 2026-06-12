import { MESSAGE_TYPE } from "@shared/constants";
import { validateMessage, validateJobData, validateChatContext } from "@shared/message-validator";
import type { ExtensionMessage, JobData, ChatContext } from "@shared/types";
import type { StorageManager } from "./storage";
import { RulesEngine } from "./rules-engine/engine";
import type { MimoClient } from "./mimo/client";
import { eventBus } from "./event-bus";
import { cleanText } from "@shared/utils";

export class MessageRouter {
  private storage: StorageManager;
  private rulesEngine: RulesEngine;
  private mimoClient: MimoClient;

  constructor(storage: StorageManager, rulesEngine: RulesEngine, mimoClient: MimoClient) {
    this.storage = storage;
    this.rulesEngine = rulesEngine;
    this.mimoClient = mimoClient;
  }

  async handle(message: unknown, sender: chrome.runtime.MessageSender): Promise<unknown> {
    if (!validateMessage(message)) {
      console.warn("[MessageRouter] Invalid message rejected:", message);
      return { error: "Invalid message" };
    }

    const msg = message as ExtensionMessage;

    switch (msg.type) {
      case MESSAGE_TYPE.JOB_DATA:
        return this.handleJobData(msg.payload, sender);
      case MESSAGE_TYPE.BOOKMARK_JOB:
        return this.handleBookmark(msg.payload as string);
      case MESSAGE_TYPE.BLACKLIST_COMPANY:
        return this.handleBlacklist(msg.payload as string);
      case MESSAGE_TYPE.CLEAR_HISTORY:
        return this.handleClearHistory();
      case MESSAGE_TYPE.GET_ALL_JOBS:
        return this.handleGetAllJobs();
      case MESSAGE_TYPE.UPDATE_CONFIG:
        return this.handleUpdateConfig(msg.payload);
      case MESSAGE_TYPE.CHAT_MESSAGE:
        return this.handleChatMessage(msg.payload);
      default:
        return { error: `Unknown message type: ${msg.type}` };
    }
  }

  private async handleJobData(payload: unknown, _sender: chrome.runtime.MessageSender): Promise<unknown> {
    // Second-pass sanitization of untrusted Content Script data
    if (!validateJobData(payload)) {
      return { error: "Invalid job data" };
    }

    const job: JobData = {
      ...payload,
      companyName: cleanText(payload.companyName),
      jobTitle: cleanText(payload.jobTitle),
      jobDescription: cleanText(payload.jobDescription),
      salaryRange: cleanText(payload.salaryRange),
      workAddress: cleanText(payload.workAddress),
      contactPerson: cleanText(payload.contactPerson),
    };

    // Check cache first
    const cached = await this.storage.getJobCache(job.jobId);
    if (cached) {
      eventBus.emit(cached);
      return cached;
    }

    // Local rules engine
    const blacklist = await this.storage.getBlacklist();
    const config = await this.storage.getUserConfig();
    const localResult = this.rulesEngine.analyze(job, blacklist, config.customFilters);

    if (localResult.riskLevel === "high_risk") {
      // High risk — skip MiMo, use local result directly
      const cache = {
        jobId: job.jobId,
        jobData: job,
        result: localResult,
        analyzedAt: Date.now(),
        expiresAt: Date.now() + 7 * 24 * 60 * 60 * 1000,
      };
      await this.storage.saveJobCache(job.jobId, cache);
      eventBus.emit(cache);
      return cache;
    }

    // Suspicious or safe — try MiMo for deep analysis
    try {
      const mimoResult = await this.mimoClient.analyze(job);
      const cache = {
        jobId: job.jobId,
        jobData: job,
        result: mimoResult,
        analyzedAt: Date.now(),
        expiresAt: Date.now() + 7 * 24 * 60 * 60 * 1000,
      };
      await this.storage.saveJobCache(job.jobId, cache);
      eventBus.emit(cache);
      return cache;
    } catch (e) {
      // MiMo failed — fall back to local result
      console.warn("[MessageRouter] MiMo analysis failed, using local result:", e);
      const cache = {
        jobId: job.jobId,
        jobData: job,
        result: localResult,
        analyzedAt: Date.now(),
        expiresAt: Date.now() + 7 * 24 * 60 * 60 * 1000,
      };
      await this.storage.saveJobCache(job.jobId, cache);
      eventBus.emit(cache);
      return cache;
    }
  }

  private async handleBookmark(jobId: string): Promise<{ bookmarked: boolean }> {
    const bookmarked = await this.storage.toggleBookmark(jobId);
    return { bookmarked };
  }

  private async handleBlacklist(company: string): Promise<{ success: boolean }> {
    await this.storage.addToBlacklist(cleanText(company));
    return { success: true };
  }

  private async handleClearHistory(): Promise<{ success: boolean }> {
    await this.storage.clearHistory();
    return { success: true };
  }

  private async handleGetAllJobs(): Promise<unknown[]> {
    return this.storage.getAllJobCaches();
  }

  private async handleUpdateConfig(payload: unknown): Promise<{ success: boolean }> {
    if (payload && typeof payload === "object") {
      await this.storage.saveUserConfig(payload as import("@shared/types").UserConfig);
    }
    return { success: true };
  }

  private async handleChatMessage(payload: unknown): Promise<unknown> {
    if (!validateChatContext(payload)) {
      console.warn("[MessageRouter] Invalid chat context:", payload);
      return { error: "Invalid chat context" };
    }

    const context: ChatContext = {
      ...payload,
      messages: payload.messages.map((m) => ({
        ...m,
        text: cleanText(m.text),
      })),
    };

    console.log("[MessageRouter] Chat message received, messages:", context.messages.length);

    try {
      const result = await this.mimoClient.generateReply(context);
      console.log("[MessageRouter] Chat reply generated:", result);
      eventBus.emitChatReply(result);
      return result;
    } catch (e) {
      console.warn("[MessageRouter] Chat reply generation failed:", e);
      return {
        replies: { formal: "", concise: "", proactive: "" },
        contextSummary: "生成失败，请重试",
      };
    }
  }
}
