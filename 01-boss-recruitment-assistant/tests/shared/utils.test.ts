import { describe, it, expect } from "vitest";
import { cleanText, generateId, formatDate, isExpired } from "@shared/utils";

describe("cleanText", () => {
  it("strips HTML tags", () => {
    expect(cleanText("<p>hello</p>")).toBe("hello");
  });

  it("collapses whitespace", () => {
    expect(cleanText("  hello   world  ")).toBe("hello world");
  });

  it("removes invisible characters", () => {
    expect(cleanText("hello​world")).toBe("helloworld");
  });

  it("handles empty string", () => {
    expect(cleanText("")).toBe("");
  });
});

describe("generateId", () => {
  it("returns a string", () => {
    expect(typeof generateId()).toBe("string");
  });

  it("returns unique values", () => {
    const ids = new Set(Array.from({ length: 100 }, () => generateId()));
    expect(ids.size).toBe(100);
  });
});

describe("formatDate", () => {
  it("formats timestamp to YYYY-MM-DD", () => {
    const ts = new Date("2026-06-11T12:00:00Z").getTime();
    expect(formatDate(ts)).toMatch(/2026-06-11/);
  });
});

describe("isExpired", () => {
  it("returns true for expired timestamps", () => {
    const eightDaysAgo = Date.now() - 8 * 24 * 60 * 60 * 1000;
    expect(isExpired(eightDaysAgo, 7)).toBe(true);
  });

  it("returns false for fresh timestamps", () => {
    const oneDayAgo = Date.now() - 1 * 24 * 60 * 60 * 1000;
    expect(isExpired(oneDayAgo, 7)).toBe(false);
  });
});
