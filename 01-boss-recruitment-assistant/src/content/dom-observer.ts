import { DEBOUNCE_MS } from "@shared/constants";
import type { JobData } from "@shared/types";
import { extractJobFromCard, extractJobFromDetail, findJobCards } from "./job-extractor";

type JobCallback = (job: JobData) => void;

export class DomObserver {
  private observer: MutationObserver | null = null;
  private seenJobs = new Set<string>();
  private debounceTimer: ReturnType<typeof setTimeout> | null = null;
  private callback: JobCallback;

  constructor(callback: JobCallback) {
    this.callback = callback;
  }

  start(): void {
    this.observeJobList();
    this.observeDetailPage();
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
    this.seenJobs.clear();
  }

  private observeJobList(): void {
    // Find job list container — try multiple selectors
    const container =
      document.querySelector("[class*='job-list-box']") ||
      document.querySelector("[class*='job-list']") ||
      document.querySelector("[class*='search-job-result']") ||
      document.querySelector("[class*='job-primary']")?.parentElement ||
      document.querySelector("[class*='job-card']")?.parentElement ||
      document.querySelector("[class*='job-box']") ||
      document.querySelector("ul");
    if (!container) {
      console.warn("[DomObserver] Job list container not found, retrying in 2s...");
      setTimeout(() => this.observeJobList(), 2000);
      return;
    }

    this.observer = new MutationObserver(() => {
      this.debouncedScan();
    });

    this.observer.observe(container, { childList: true, subtree: true });
    // Initial scan
    this.scanJobCards();
  }

  private observeDetailPage(): void {
    // Check if we're on a detail page
    if (!window.location.pathname.includes("/job_detail")) return;

    const tryExtract = (retries: number) => {
      const job = extractJobFromDetail();
      if (job && !this.seenJobs.has(job.jobId)) {
        this.seenJobs.add(job.jobId);
        this.callback(job);
      } else if (retries > 0) {
        setTimeout(() => tryExtract(retries - 1), 1500);
      }
    };
    tryExtract(5); // retry up to 5 times over 7.5s
  }

  private debouncedScan(): void {
    if (this.debounceTimer) clearTimeout(this.debounceTimer);
    this.debounceTimer = setTimeout(() => this.scanJobCards(), DEBOUNCE_MS);
  }

  private scanJobCards(): void {
    const cards = findJobCards();
    for (const card of cards) {
      const job = extractJobFromCard(card);
      if (job && !this.seenJobs.has(job.jobId)) {
        this.seenJobs.add(job.jobId);
        this.callback(job);
      }
    }
  }

}
