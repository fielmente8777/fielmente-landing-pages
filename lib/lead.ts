// Shared by the browser form and the /api/lead route so both apply the same rules.
import { AUDIT_CODES } from "@/lib/auditOffer";

/** Same codes as the audit form, so visitors from every country we advertise in can pick theirs. */
export const COUNTRY_CODES: readonly string[] = AUDIT_CODES;

export const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

/**
 * Digits-only phone number, or null when it is not valid for the country.
 * India: a 10-digit mobile (a leading 0 is dropped). Elsewhere: 7 to 15 digits,
 * so Gulf and other short numbers are accepted. Spaces, dashes, dots and brackets are fine.
 * People often type the country code again ("+44 7123…" or "0044 7123…"): it is kept once,
 * and a number typed with a different country's code is refused.
 */
export function normalisePhone(countryCode: string, raw: string): string | null {
  let digits = raw.replace(/\D/g, "");
  if (/^[\s(]*(\+|00)/.test(raw)) {
    const code = countryCode.replace(/\D/g, "");
    digits = digits.replace(/^00/, "");
    if (!digits.startsWith(code)) return null;
    digits = digits.slice(code.length);
  }
  if (countryCode === "+91") {
    if (digits.length === 11 && digits.startsWith("0")) digits = digits.slice(1);
    return digits.length === 10 ? digits : null;
  }
  return digits.length >= 7 && digits.length <= 15 ? digits : null;
}

/** Body the landing-page form sends to /api/lead. */
export type LeadRequest = {
  name: string;
  countryCode: string;
  phone: string;
  email: string;
  /** Page title before " | Fielmente", e.g. "Resort Marketing Agency — Ads, SEO, OTA & Revenue". */
  pageName: string;
  pagePath: string;
  /** Full page URL including UTM / gclid parameters. */
  sourceUrl: string;
  /** Honeypot: hidden from people, so anything here means a bot. */
  company?: string;
  /** Milliseconds between the form appearing and being sent (-1 when unknown). */
  elapsedMs?: number;
  /** Cloudflare Turnstile token, when the widget is on. */
  turnstileToken?: string;
};
