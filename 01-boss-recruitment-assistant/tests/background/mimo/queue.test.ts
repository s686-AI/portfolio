import { describe, it, expect } from "vitest";
import { TaskQueue } from "../../../src/background/mimo/queue";

describe("TaskQueue", () => {
  it("executes tasks up to concurrency limit", async () => {
    const queue = new TaskQueue(2);
    const results: number[] = [];
    const task = (n: number) => async () => {
      await new Promise((r) => setTimeout(r, 10));
      results.push(n);
      return n;
    };

    const p = Promise.all([queue.add(task(1)), queue.add(task(2)), queue.add(task(3))]);
    await p;
    expect(results).toHaveLength(3);
  });

  it("rejects when queue is full", async () => {
    const queue = new TaskQueue(1, { maxQueued: 1 });
    const slow = () => () => new Promise((r) => setTimeout(r, 100));
    queue.add(slow());
    queue.add(slow());
    await expect(queue.add(slow())).rejects.toThrow("Queue full");
  });
});
