import type { JobData, MimoAnalysisResult, ChatContext, ChatReplyResult } from "@shared/types";
import { MIMO_DEFAULTS } from "@shared/constants";
import { buildAnalysisPrompt } from "./prompt";
import { buildChatReplyPrompt } from "./chat-prompt";
import { withRetry } from "./retry";
import { TaskQueue } from "./queue";
import type { StorageManager } from "../storage";

export class MimoClient {
  private queue = new TaskQueue(MIMO_DEFAULTS.MAX_CONCURRENT);
  private circuitBroken = false;
  private failCount = 0;
  private storage: StorageManager;

  constructor(storage: StorageManager) {
    this.storage = storage;
  }

  private async callApi<T>(systemPrompt: string, userPrompt: string, temperature: number): Promise<T> {
    const config = await this.storage.getUserConfig();
    const apiKey = await this.storage.getApiKey();

    if (!apiKey) {
      console.error("[MiMo] API Key not configured! Please set it in the extension settings.");
      throw new Error("MiMo API not configured — please set API Key in settings");
    }

    const rawEndpoint = config.mimoApiEndpoint || "https://api.xiaomimimo.com/v1/chat/completions";

    return withRetry(async () => {
      const controller = new AbortController();
      const timeout = setTimeout(() => controller.abort(), MIMO_DEFAULTS.TIMEOUT_MS);
      const isAnthropic = rawEndpoint.includes("anthropic");

      let endpoint = rawEndpoint.replace(/\/+$/, "");
      if (isAnthropic && !endpoint.endsWith("/v1/messages")) {
        endpoint += "/v1/messages";
      } else if (!isAnthropic && !endpoint.endsWith("/v1/chat/completions")) {
        endpoint += "/v1/chat/completions";
      }

      try {
        const headers: Record<string, string> = {
          "Content-Type": "application/json",
        };
        const model = "mimo-v2.5-pro";
        let body: string;

        if (isAnthropic) {
          headers["api-key"] = apiKey;
          body = JSON.stringify({
            model,
            max_tokens: 4096,
            system: systemPrompt,
            messages: [{ role: "user", content: userPrompt }],
            temperature,
          });
        } else {
          headers["api-key"] = apiKey;
          body = JSON.stringify({
            model,
            messages: [
              { role: "system", content: systemPrompt },
              { role: "user", content: userPrompt },
            ],
            temperature,
          });
        }

        console.log("[MiMo] Request:", { endpoint, isAnthropic, keyPrefix: apiKey.substring(0, 5) + "..." });

        const response = await fetch(endpoint, {
          method: "POST",
          headers,
          body,
          signal: controller.signal,
        });

        if (!response.ok) {
          const errText = await response.text().catch(() => "");
          console.error("[MiMo] API error:", response.status, errText);
          throw new Error(`MiMo API error: ${response.status} ${errText}`);
        }

        const data = await response.json();
        let content: string | undefined;

        if (isAnthropic) {
          content = data.content?.[0]?.text;
        } else {
          content = data.choices?.[0]?.message?.content;
        }

        console.log("[MiMo] Raw content:", content?.substring(0, 500));

        if (!content) {
          console.error("[MiMo] Empty response:", JSON.stringify(data));
          throw new Error("Empty MiMo response");
        }

        const jsonMatch = content.match(/\{[\s\S]*\}/);
        if (!jsonMatch) {
          console.error("[MiMo] No JSON in content:", content);
          throw new Error("No JSON found in response");
        }

        const parsed = JSON.parse(jsonMatch[0]) as T;
        console.log("[MiMo] Parsed JSON:", JSON.stringify(parsed));
        return parsed;
      } finally {
        clearTimeout(timeout);
      }
    });
  }

  async analyze(job: JobData): Promise<MimoAnalysisResult> {
    if (this.circuitBroken) {
      throw new Error("Circuit breaker open — too many consecutive failures");
    }

    return this.queue.add(async () => {
      const result = await this.callApi<MimoAnalysisResult>(
        "你是招聘风险分析专家，只返回JSON格式结果。不要输出任何非JSON内容。",
        buildAnalysisPrompt(job),
        0.3,
      );
      this.failCount = 0;
      return result;
    });
  }

  async generateReply(context: ChatContext): Promise<ChatReplyResult> {
    if (this.circuitBroken) {
      console.error("[MiMo] Circuit breaker open — too many consecutive failures");
      throw new Error("Circuit breaker open — too many consecutive failures");
    }

    console.log("[MiMo] generateReply called, messages:", context.messages.length);
    return this.queue.add(async () => {
      const result = await this.callApi<ChatReplyResult>(
        "你是求职沟通专家，只返回JSON格式结果。不要输出任何非JSON内容。",
        buildChatReplyPrompt(context),
        0.5,
      );
      this.failCount = 0;
      console.log("[MiMo] generateReply result:", result);
      return result;
    });
  }

  recordFailure(): void {
    this.failCount++;
    if (this.failCount >= MIMO_DEFAULTS.RETRY_COUNT * 2) {
      this.circuitBroken = true;
      setTimeout(() => {
        this.circuitBroken = false;
        this.failCount = 0;
      }, 60000); // Reset after 1 minute
    }
  }

  get isCircuitBroken(): boolean {
    return this.circuitBroken;
  }
}
