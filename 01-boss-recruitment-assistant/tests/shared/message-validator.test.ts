import { describe, it, expect } from "vitest";
import { validateMessage, validateJobData } from "@shared/message-validator";
import { MESSAGE_TYPE } from "@shared/constants";

describe("validateMessage", () => {
  it("accepts valid message", () => {
    const msg = {
      type: MESSAGE_TYPE.JOB_DATA,
      payload: {},
      source: "content",
      timestamp: Date.now(),
    };
    expect(validateMessage(msg)).toBe(true);
  });

  it("rejects message with invalid type", () => {
    const msg = { type: "INVALID", payload: {}, source: "content", timestamp: Date.now() };
    expect(validateMessage(msg)).toBe(false);
  });

  it("rejects message with invalid source", () => {
    const msg = { type: MESSAGE_TYPE.JOB_DATA, payload: {}, source: "hacker", timestamp: Date.now() };
    expect(validateMessage(msg)).toBe(false);
  });

  it("rejects null input", () => {
    expect(validateMessage(null)).toBe(false);
  });

  it("rejects message missing fields", () => {
    expect(validateMessage({ type: MESSAGE_TYPE.JOB_DATA })).toBe(false);
  });
});

describe("validateJobData", () => {
  it("accepts valid job data", () => {
    const job = {
      jobId: "123",
      companyName: "TestCo",
      jobTitle: "Dev",
      salaryRange: "10-20K",
      workAddress: "Beijing",
      jobDescription: "Do stuff",
      contactPerson: "HR",
      jobLink: "https://example.com",
      extractedAt: Date.now(),
    };
    expect(validateJobData(job)).toBe(true);
  });

  it("rejects job data missing required fields", () => {
    expect(validateJobData({ jobId: "123" })).toBe(false);
  });

  it("rejects null input", () => {
    expect(validateJobData(null)).toBe(false);
  });
});
