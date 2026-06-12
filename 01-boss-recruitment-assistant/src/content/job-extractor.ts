import type { JobData } from "@shared/types";
import { cleanJobText } from "./text-cleaner";
import { generateId } from "@shared/utils";

// Boss直聘 DOM selectors — partial attribute matching for hashed class names
function q(parent: Element | Document, ...selectors: string[]): Element | null {
  for (const sel of selectors) {
    const el = parent.querySelector(sel);
    if (el) return el;
  }
  return null;
}

const SEL = {
  // Job list card containers (order matters — most specific first)
  JOB_CARD: [
    "[class*='job-card-body']",
    "[class*='job-card-wrapper']",
    "[class*='job-primary']",
    "[class*='job-card']",
  ],
  // Job title
  JOB_TITLE: [
    "[class*='job-title']",
    "[class*='job-name']",
    "h3",
    "[class*='title']",
  ],
  // Company name — look inside company-info container
  COMPANY_NAME: [
    "[class*='company-name']",
    "[class*='company-info'] a",
    "[class*='company-info']",
    "[class*='company'] a",
    "[class*='company']",
  ],
  // Salary
  SALARY: ["[class*='salary']"],
  // Address / area
  ADDRESS: [
    "[class*='job-area']",
    "[class*='job-card-location']",
    "[class*='area']",
    "[class*='location']",
  ],
  // Link to job detail
  JOB_LINK: "a[href*='/job_detail']",

  // Job detail page — scoped to job-primary container
  DETAIL_TITLE: [
    "[class*='job-primary'] [class*='job-title']",
    "[class*='job-title']",
    "[class*='name']",
    "h1",
  ],
  DETAIL_COMPANY: [
    "[class*='company-name']",
    "[class*='company-info'] .name",
    "[class*='company-info'] a",
    "[class*='company-info']",
    "[class*='sider-company'] [class*='name']",
    "[class*='sider-company'] a",
    "[class*='company'] a",
    "[class*='company']",
  ],
  DETAIL_SALARY: [
    "[class*='job-primary'] [class*='salary']",
    "[class*='salary']",
  ],
  DETAIL_ADDRESS: [
    "[class*='job-address']",
    "[class*='job-primary'] [class*='area']",
    "[class*='job-card-location']",
    "[class*='address']",
    "[class*='area']",
  ],
  DETAIL_DESC: [
    "[class*='job-detail'] [class*='text']",
    "[class*='job-detail'] [class*='content']",
    "[class*='job-sec-text']",
    "[class*='job-box'] [class*='text']",
    "[class*='description']",
  ],
  DETAIL_CONTACT: [
    "[class*='info-primary'] [class*='name']",
    "[class*='job-primary'] [class*='name']",
  ],
};

// Find all job card elements on the page
export function findJobCards(): Element[] {
  for (const sel of SEL.JOB_CARD) {
    const cards = document.querySelectorAll(sel);
    if (cards.length > 0) return Array.from(cards);
  }
  return [];
}

export function extractJobFromCard(card: Element): JobData | null {
  try {
    const titleEl = q(card, ...SEL.JOB_TITLE);
    const companyEl = q(card, ...SEL.COMPANY_NAME);
    const salaryEl = q(card, ...SEL.SALARY);
    const addressEl = q(card, ...SEL.ADDRESS);
    const linkEl = card.querySelector(SEL.JOB_LINK) as HTMLAnchorElement;

    if (!titleEl || !companyEl) return null;

    const jobTitle = cleanJobText(titleEl.textContent || "");
    const companyName = cleanJobText(companyEl.textContent || "");
    if (!jobTitle || !companyName) return null;

    const salaryRange = cleanJobText(salaryEl?.textContent || "");
    const workAddress = cleanJobText(addressEl?.textContent || "");
    const jobLink = linkEl?.href || window.location.href;

    // Extract jobId from URL or generate
    const urlMatch = jobLink.match(/\/job_detail\/([^.?]+)/);
    const jobId = urlMatch ? urlMatch[1] : generateId();

    return {
      jobId,
      companyName,
      jobTitle,
      salaryRange,
      workAddress,
      jobDescription: "",
      contactPerson: "",
      jobLink,
      extractedAt: Date.now(),
    };
  } catch (e) {
    console.warn("[JobExtractor] Failed to extract from card:", e);
    return null;
  }
}

export function extractJobFromDetail(): JobData | null {
  try {
    const titleEl = q(document, ...SEL.DETAIL_TITLE);
    const companyEl = q(document, ...SEL.DETAIL_COMPANY);
    const salaryEl = q(document, ...SEL.DETAIL_SALARY);
    const addressEl = q(document, ...SEL.DETAIL_ADDRESS);
    const descEl = q(document, ...SEL.DETAIL_DESC);
    const contactEl = q(document, ...SEL.DETAIL_CONTACT);

    if (!titleEl || !companyEl) return null;

    const urlMatch = window.location.pathname.match(/\/job_detail\/([^.?]+)/);
    const jobId = urlMatch ? urlMatch[1] : generateId();

    return {
      jobId,
      companyName: cleanJobText(companyEl.textContent || ""),
      jobTitle: cleanJobText(titleEl.textContent || ""),
      salaryRange: cleanJobText(salaryEl?.textContent || ""),
      workAddress: cleanJobText(addressEl?.textContent || ""),
      jobDescription: cleanJobText(descEl?.textContent || ""),
      contactPerson: cleanJobText(contactEl?.textContent || ""),
      jobLink: window.location.href,
      extractedAt: Date.now(),
    };
  } catch (e) {
    console.warn("[JobExtractor] Failed to extract from detail:", e);
    return null;
  }
}
