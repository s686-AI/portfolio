import type { RiskLevel } from "@shared/constants";
import { RISK_LEVEL } from "@shared/constants";
import { findJobCards } from "./job-extractor";

const HIGHLIGHT_COLORS: Record<RiskLevel, string> = {
  [RISK_LEVEL.HIGH_RISK]: "#da3633",
  [RISK_LEVEL.SUSPICIOUS]: "#d29922",
  [RISK_LEVEL.SAFE]: "#238636",
};

const HIGHLIGHT_BORDER = "3px solid";

export function highlightJobCard(jobId: string, riskLevel: RiskLevel): void {
  const cards = findJobCards();
  for (const card of cards) {
    const link = card.querySelector(
      'a[href*="/job_detail"]'
    ) as HTMLAnchorElement;
    if (!link) continue;

    const urlMatch = link.href.match(/\/job_detail\/([^.?]+)/);
    if (urlMatch && urlMatch[1] === jobId) {
      (card as HTMLElement).style.borderLeft = `${HIGHLIGHT_BORDER} ${HIGHLIGHT_COLORS[riskLevel]}`;
      (card as HTMLElement).style.borderRadius = "4px";
      (card as HTMLElement).style.paddingLeft = "8px";
      break;
    }
  }
}

export function clearHighlights(): void {
  const cards = findJobCards();
  for (const card of cards) {
    (card as HTMLElement).style.borderLeft = "";
    (card as HTMLElement).style.borderRadius = "";
    (card as HTMLElement).style.paddingLeft = "";
  }
}
