import { describe, it, expect, vi, beforeEach } from "vitest";

// Mock chrome.storage.local
const store: Record<string, unknown> = {};
const mockChrome = {
  storage: {
    local: {
      get: vi.fn((keys: string | string[] | null) => {
        const result: Record<string, unknown> = {};
        if (keys === null) {
          return Promise.resolve({ ...store });
        }
        const keyList = Array.isArray(keys) ? keys : [keys];
        for (const k of keyList) {
          if (k in store) result[k] = store[k];
        }
        return Promise.resolve(result);
      }),
      set: vi.fn((items: Record<string, unknown>) => {
        Object.assign(store, items);
        return Promise.resolve();
      }),
      remove: vi.fn((keys: string | string[]) => {
        const keyList = Array.isArray(keys) ? keys : [keys];
        for (const k of keyList) delete store[k];
        return Promise.resolve();
      }),
    },
  },
};
vi.stubGlobal("chrome", mockChrome);

import { StorageManager } from "../../src/background/storage";

describe("StorageManager", () => {
  let sm: StorageManager;

  beforeEach(() => {
    Object.keys(store).forEach((k) => delete store[k]);
    vi.clearAllMocks();
    sm = new StorageManager();
  });

  it("saves and retrieves job cache", async () => {
    const cache = {
      jobId: "j1",
      jobData: {
        jobId: "j1",
        companyName: "A",
        jobTitle: "B",
        salaryRange: "10K",
        workAddress: "X",
        jobDescription: "D",
        contactPerson: "C",
        jobLink: "L",
        extractedAt: Date.now(),
      },
      result: { riskScore: 10, riskLevel: "safe" as const, riskPoints: [], source: "local" as const },
      analyzedAt: Date.now(),
      expiresAt: Date.now() + 7 * 86400000,
    };
    await sm.saveJobCache("j1", cache);
    const retrieved = await sm.getJobCache("j1");
    expect(retrieved).toEqual(cache);
  });

  it("returns null for missing cache key", async () => {
    const result = await sm.getJobCache("nonexistent");
    expect(result).toBeNull();
  });

  it("saves and retrieves blacklist", async () => {
    await sm.saveBlacklist(["BadCo", "ScamInc"]);
    const list = await sm.getBlacklist();
    expect(list).toEqual(["BadCo", "ScamInc"]);
  });

  it("appends to blacklist without duplicates", async () => {
    await sm.saveBlacklist(["A", "B"]);
    await sm.addToBlacklist("B");
    await sm.addToBlacklist("C");
    const list = await sm.getBlacklist();
    expect(list).toEqual(["A", "B", "C"]);
  });
});
