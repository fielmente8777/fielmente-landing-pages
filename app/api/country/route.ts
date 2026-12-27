// Two-letter country (what Vercel sends) to its phone code, for the codes the forms offer (AUDIT_CODES).
const PHONE_CODES: Record<string, string> = {
  AE: "+971", AT: "+43", AU: "+61", BE: "+32", BR: "+55", BT: "+975", CA: "+1", CH: "+41",
  DE: "+49", DK: "+45", EG: "+20", ES: "+34", FI: "+358", FR: "+33", GB: "+44", GR: "+30",
  HR: "+385", ID: "+62", IE: "+353", IN: "+91", IS: "+354", IT: "+39", JP: "+81", KE: "+254",
  LK: "+94", LU: "+352", MA: "+212", MU: "+230", MV: "+960", MX: "+52", MY: "+60", NL: "+31",
  NO: "+47", NP: "+977", NZ: "+64", OM: "+968", PH: "+63", PT: "+351", QA: "+974", SA: "+966",
  SC: "+248", SE: "+46", SG: "+65", TH: "+66", TR: "+90", TZ: "+255", US: "+1", VN: "+84",
  ZA: "+27",
};

/**
 * The visitor's phone code, e.g. { code: "+49" }, so forms can preselect it. Vercel works the country
 * out from the connection and sends it in this header; nothing is stored. null when it is unknown
 * (for example on localhost) or not offered, and forms keep their own default.
 */
export function GET(request: Request) {
  const country = (request.headers.get("x-vercel-ip-country") || "").toUpperCase();
  return Response.json({ code: PHONE_CODES[country] ?? null }, { headers: { "Cache-Control": "private, no-store" } });
}
