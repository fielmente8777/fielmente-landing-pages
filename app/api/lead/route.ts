import { COUNTRY_CODES, EMAIL_PATTERN, normalisePhone } from "@/lib/lead";
import { looksRandomMessage, MIN_FILL_MS, nameError, phoneError } from "@/lib/leadGuard";

// Bot filters (same rules as fielmente.com /api/lead):
//   honeypot filled, form sent in under 3 s, random-letter message -> dropped with a fake "ok"
//   random-letter name, impossible +91 number                      -> refused
//   same phone within 10 min, more than 5 leads per IP in 10 min   -> dropped (kept in memory, capped)
//   Cloudflare Turnstile, when NEXT_PUBLIC_TURNSTILE_SITE_KEY and TURNSTILE_SECRET_KEY are both set
const WINDOW_MS = 10 * 60 * 1000;
const MAX_PER_IP = 5;
const MAX_TRACKED = 5000;
const recentPhones = new Map<string, number>();
const recentByIp = new Map<string, number[]>();

function prune(now: number) {
  recentPhones.forEach((t, k) => {
    if (now - t > WINDOW_MS) recentPhones.delete(k);
  });
  recentByIp.forEach((ts, k) => {
    const keep = ts.filter((t) => now - t <= WINDOW_MS);
    if (keep.length) recentByIp.set(k, keep);
    else recentByIp.delete(k);
  });
  while (recentPhones.size > MAX_TRACKED) recentPhones.delete(recentPhones.keys().next().value as string);
  while (recentByIp.size > MAX_TRACKED) recentByIp.delete(recentByIp.keys().next().value as string);
}

async function turnstilePasses(token: string, ip: string): Promise<boolean> {
  const secret = process.env.TURNSTILE_SECRET_KEY;
  if (!secret || !process.env.NEXT_PUBLIC_TURNSTILE_SITE_KEY) return true;
  if (!token) return false;
  try {
    const res = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", {
      method: "POST",
      body: new URLSearchParams({ secret, response: token, remoteip: ip }),
      signal: AbortSignal.timeout(5000),
    });
    return Boolean(((await res.json()) as { success?: boolean }).success);
  } catch (e) {
    console.error("turnstile check failed", e);
    return true; // Cloudflare unreachable: keep the lead.
  }
}

// Same Eazotel CRM endpoint and domain the fielmente.com forms post to.
const CRM_URL = process.env.CRM_ENDPOINT ?? "https://gn.eazotel.com/api/v1/public/leads";
const CRM_DOMAIN = process.env.CRM_DOMAIN ?? "fielmente";

function text(value: unknown, max: number) {
  return typeof value === "string" ? value.trim().slice(0, max) : "";
}

/** Pretends success so bots move on, and logs enough to tell a bot from a real visitor later. */
function dropped(reason: string, body: Record<string, unknown>, request: Request) {
  const url = text(body.sourceUrl, 2000);
  const page = text(body.pagePath, 100);
  const fromAd = /[?&](gclid|gbraid|wbraid)=/.test(url);
  const phone = (text(body.countryCode, 5) + text(body.phone, 40)).replace(/\d(?=\d{3})/g, "•");
  const country = request.headers.get("x-vercel-ip-country") || "?";
  const agent = (request.headers.get("user-agent") || "none").slice(0, 160);
  console.warn(`[lead] dropped (${reason}) ${phone} page=${page} ad=${fromAd} ms=${Number(body.elapsedMs)} country=${country} agent=${agent}`);
  return reply(true);
}

function reply(ok: boolean, status = 200) {
  return Response.json({ ok }, { status });
}

/** `saved` tells the page this is a real lead: only then does it count a conversion. */
function savedReply() {
  return Response.json({ ok: true, saved: true });
}

/**
 * Saves a landing-page lead in the Eazotel CRM. Responds { ok: true, saved: true } only after
 * the CRM confirms (success: true). A dropped bot or duplicate gets { ok: true } without `saved`,
 * so the page thanks the sender but does not count a conversion in Google Ads.
 */
export async function POST(request: Request) {
  let body: Record<string, unknown>;
  try {
    body = await request.json();
  } catch {
    return reply(false, 400);
  }

  // Honeypot field is invisible to people; pretend success so bots move on.
  if (text(body.company, 200)) return dropped("honeypot", body, request);
  // Forms sent within 3 seconds of appearing (or with no timing at all) are bots.
  if (typeof body.elapsedMs !== "number" || body.elapsedMs < MIN_FILL_MS) return dropped("too fast", body, request);
  if (looksRandomMessage(text(body.description, 1500))) return dropped("random message", body, request);

  const name = text(body.name, 100);
  const email = text(body.email, 200);
  const countryCode = text(body.countryCode, 5);
  const phone = (body.formPurpose === "audit" ? /^\+\d{1,4}$/.test(countryCode) : COUNTRY_CODES.includes(countryCode))
    ? normalisePhone(countryCode, text(body.phone, 40))
    : null;
  if (!name || (!(body.formPurpose === "audit" && !email) && !EMAIL_PATTERN.test(email)) || !phone) return reply(false, 400);

  if (nameError(name) || (countryCode === "+91" && phoneError(countryCode, phone))) return reply(false, 400);

  const ip = (request.headers.get("x-forwarded-for") || "").split(",")[0].trim() || "unknown";
  const now = Date.now();
  prune(now);
  const fullPhone = countryCode + phone;
  if (recentPhones.has(fullPhone)) return dropped("duplicate", body, request);
  const ipTimes = recentByIp.get(ip) ?? [];
  if (ipTimes.length >= MAX_PER_IP) return dropped("too many from one IP", body, request);
  if (!(await turnstilePasses(text(body.turnstileToken, 4000), ip))) return reply(false, 400);
  recentPhones.set(fullPhone, now);
  recentByIp.set(ip, [...ipTimes, now]);

  const pageName = text(body.pageName, 150);
  const pagePath = text(body.pagePath, 100);

  try {
    const res = await fetch(CRM_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify({
        domain: CRM_DOMAIN,
        name: name,
        email,
        phone: countryCode + phone,
        message: `Landing page: ${pageName} (lp.fielmente.com${pagePath})` + (body.formPurpose === "audit" ? "\n" + text(body.description, 1500) : ""),
        source: "webform",
        sourceUrl: text(body.sourceUrl, 2000),
      }),
      signal: AbortSignal.timeout(10_000),
    });
    const data = (await res.json().catch(() => null)) as { success?: unknown; error?: { message?: unknown } } | null;
    if (res.ok && data?.success) return savedReply();
    console.error("CRM did not save lead", res.status, data?.error?.message);
    recentPhones.delete(fullPhone);
  } catch (error) {
    console.error("CRM request failed", error);
    recentPhones.delete(fullPhone);
  }
  return reply(false, 502);
}
