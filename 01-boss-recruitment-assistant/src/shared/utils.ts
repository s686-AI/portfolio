export function cleanText(text: string): string {
  return text
    .replace(/<[^>]*>/g, "")
    .replace(/[\u200B-\u200F\u2028-\u202F\u2060-\u206F\uFEFF]/g, "")
    .replace(/\s+/g, " ")
    .trim();
}

export function generateId(): string {
  return `${Date.now()}-${Math.random().toString(36).slice(2, 9)}`;
}

export function formatDate(timestamp: number): string {
  return new Date(timestamp).toISOString().slice(0, 10);
}

export function isExpired(timestamp: number, maxDays: number): boolean {
  const maxMs = maxDays * 24 * 60 * 60 * 1000;
  return Date.now() - timestamp > maxMs;
}
