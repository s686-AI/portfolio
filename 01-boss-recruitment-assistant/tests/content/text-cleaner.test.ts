import { describe, it, expect } from "vitest";
import { cleanJobText } from "../../src/content/text-cleaner";

describe("cleanJobText", () => {
  it("strips HTML and normalizes whitespace", () => {
    expect(cleanJobText("<p>  hello  <br>  world  </p>")).toBe("hello world");
  });

  it("removes ad-like text", () => {
    expect(cleanJobText("招人啦！点击查看详情")).toBe("招人啦！");
  });

  it("handles plain text", () => {
    expect(cleanJobText("正常岗位描述")).toBe("正常岗位描述");
  });
});
