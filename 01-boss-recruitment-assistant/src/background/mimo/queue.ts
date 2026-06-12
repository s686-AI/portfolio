import { MIMO_DEFAULTS } from "@shared/constants";

interface QueuedTask<T> {
  fn: () => Promise<T>;
  resolve: (value: T) => void;
  reject: (reason: Error) => void;
}

export class TaskQueue {
  private running = 0;
  private queue: QueuedTask<unknown>[] = [];
  private maxConcurrent: number;
  private maxQueued: number;

  constructor(maxConcurrent: number = MIMO_DEFAULTS.MAX_CONCURRENT, opts?: { maxQueued?: number }) {
    this.maxConcurrent = maxConcurrent;
    this.maxQueued = opts?.maxQueued ?? 50;
  }

  add<T>(fn: () => Promise<T>): Promise<T> {
    if (this.queue.length >= this.maxQueued) {
      return Promise.reject(new Error("Queue full"));
    }

    return new Promise<T>((resolve, reject) => {
      this.queue.push({
        fn: fn as () => Promise<unknown>,
        resolve: resolve as (v: unknown) => void,
        reject,
      });
      this.processNext();
    });
  }

  private processNext(): void {
    if (this.running >= this.maxConcurrent || this.queue.length === 0) return;

    const task = this.queue.shift()!;
    this.running++;

    task
      .fn()
      .then(task.resolve)
      .catch(task.reject)
      .finally(() => {
        this.running--;
        this.processNext();
      });
  }

  get pending(): number {
    return this.queue.length;
  }

  get active(): number {
    return this.running;
  }
}
