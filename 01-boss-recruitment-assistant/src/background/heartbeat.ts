import { HEARTBEAT_INTERVAL_MS } from "@shared/constants";

export class Heartbeat {
  private timer: ReturnType<typeof setInterval> | null = null;

  start(): void {
    if (this.timer) return;
    this.timer = setInterval(() => {
      // Lightweight keep-alive — chrome.storage access keeps SW alive
      chrome.storage.local.get("_heartbeat").catch(() => {});
    }, HEARTBEAT_INTERVAL_MS);
  }

  stop(): void {
    if (this.timer) {
      clearInterval(this.timer);
      this.timer = null;
    }
  }
}
