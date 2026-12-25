"use client";

import { useEffect, useState } from "react";

// One request per page load, shared by every form on the page.
let request: Promise<string | null> | undefined;

function loadCode() {
  request ??= fetch("/api/country")
    .then((res) => (res.ok ? res.json() : null))
    .then((data: { code?: string | null } | null) => data?.code || null)
    .catch(() => null);
  return request;
}

/** Phone code of the country the visitor is browsing from, or null until it is known. */
export default function useVisitorCode() {
  const [code, setCode] = useState<string | null>(null);
  useEffect(() => {
    let active = true;
    loadCode().then((found) => {
      if (active) setCode(found);
    });
    return () => {
      active = false;
    };
  }, []);
  return code;
}
