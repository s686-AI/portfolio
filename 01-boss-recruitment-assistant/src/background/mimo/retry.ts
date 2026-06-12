import { MIMO_DEFAULTS } from "@shared/constants";

export async function withRetry<T>(
  fn: () => Promise<T>,
  maxRetries: number = MIMO_DEFAULTS.RETRY_COUNT
): Promise<T> {
  let lastError: Error | undefined;
  for (let attempt = 0; attempt <= maxRetries; attempt++) {
    try {
      return await fn();
    } catch (e) {
      lastError = e instanceof Error ? e : new Error(String(e));
      if (attempt < maxRetries) {
        // Exponential backoff: 1s, 2s, 4s
        await new Promise((r) => setTimeout(r, 1000 * Math.pow(2, attempt)));
      }
    }
  }
  throw lastError;
}
