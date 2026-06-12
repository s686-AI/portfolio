import { STORAGE_KEY, CACHE_EXPIRY_DAYS } from "@shared/constants";
import type { JobAnalysisCache, UserConfig } from "@shared/types";
import { isExpired } from "@shared/utils";

export class StorageManager {
  async getJobCache(jobId: string): Promise<JobAnalysisCache | null> {
    const key = `${STORAGE_KEY.JOB_CACHE}${jobId}`;
    const result = await chrome.storage.local.get(key);
    const cache = result[key] as JobAnalysisCache | undefined;
    if (!cache) return null;
    if (isExpired(cache.analyzedAt, CACHE_EXPIRY_DAYS)) {
      await chrome.storage.local.remove(key);
      return null;
    }
    return cache;
  }

  async saveJobCache(jobId: string, cache: JobAnalysisCache): Promise<void> {
    await chrome.storage.local.set({ [`${STORAGE_KEY.JOB_CACHE}${jobId}`]: cache });
  }

  async getBlacklist(): Promise<string[]> {
    const result = await chrome.storage.local.get(STORAGE_KEY.COMPANY_BLACKLIST);
    return (result[STORAGE_KEY.COMPANY_BLACKLIST] as string[]) || [];
  }

  async saveBlacklist(list: string[]): Promise<void> {
    await chrome.storage.local.set({ [STORAGE_KEY.COMPANY_BLACKLIST]: list });
  }

  async addToBlacklist(company: string): Promise<void> {
    const list = await this.getBlacklist();
    if (!list.includes(company)) {
      list.push(company);
      await this.saveBlacklist(list);
    }
  }

  async getBookmarks(): Promise<string[]> {
    const result = await chrome.storage.local.get(STORAGE_KEY.BOOKMARKED_JOBS);
    return (result[STORAGE_KEY.BOOKMARKED_JOBS] as string[]) || [];
  }

  async toggleBookmark(jobId: string): Promise<boolean> {
    const list = await this.getBookmarks();
    const idx = list.indexOf(jobId);
    if (idx >= 0) {
      list.splice(idx, 1);
      await chrome.storage.local.set({ [STORAGE_KEY.BOOKMARKED_JOBS]: list });
      return false;
    }
    list.push(jobId);
    await chrome.storage.local.set({ [STORAGE_KEY.BOOKMARKED_JOBS]: list });
    return true;
  }

  async getUserConfig(): Promise<UserConfig> {
    const result = await chrome.storage.local.get(STORAGE_KEY.USER_CONFIG);
    return (result[STORAGE_KEY.USER_CONFIG] as UserConfig) || { mimoApiEndpoint: "" };
  }

  async saveUserConfig(config: UserConfig): Promise<void> {
    await chrome.storage.local.set({ [STORAGE_KEY.USER_CONFIG]: config });
  }

  async getApiKey(): Promise<string> {
    const result = await chrome.storage.local.get(STORAGE_KEY.ENCRYPTED_API_KEY);
    return (result[STORAGE_KEY.ENCRYPTED_API_KEY] as string) || "";
  }

  async saveApiKey(key: string): Promise<void> {
    await chrome.storage.local.set({ [STORAGE_KEY.ENCRYPTED_API_KEY]: key });
  }

  async getAllJobCaches(): Promise<JobAnalysisCache[]> {
    const all = await chrome.storage.local.get(null);
    return Object.entries(all)
      .filter(([k]) => k.startsWith(STORAGE_KEY.JOB_CACHE))
      .map(([, v]) => v as JobAnalysisCache)
      .filter((c) => !isExpired(c.analyzedAt, CACHE_EXPIRY_DAYS));
  }

  async clearHistory(): Promise<void> {
    const all = await chrome.storage.local.get(null);
    const keysToRemove = Object.keys(all).filter((k) => k.startsWith(STORAGE_KEY.JOB_CACHE));
    if (keysToRemove.length > 0) {
      await chrome.storage.local.remove(keysToRemove);
    }
    await chrome.storage.local.remove(STORAGE_KEY.JOB_HISTORY);
  }
}
