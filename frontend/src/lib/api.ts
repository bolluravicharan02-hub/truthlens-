import type { Analysis, DemoSummary, HealthStatus, HistoryItem, LearnModule } from "./types";

const SESSION_KEY = "truthlens_session";

export function getSessionId(): string {
  let id = localStorage.getItem(SESSION_KEY);
  if (!id) {
    id = crypto.randomUUID();
    localStorage.setItem(SESSION_KEY, id);
  }
  return id;
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  headers.set("X-Session-Id", getSessionId());
  if (init.body && !(init.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  let res: Response;
  try {
    res = await fetch(path, { ...init, headers });
  } catch {
    throw new Error("We could not reach the TruthLens service. Check your connection and try again.");
  }
  if (!res.ok) {
    let detail = "Something went wrong. Please try again.";
    try {
      const data = await res.json();
      if (typeof data?.detail === "string") detail = data.detail;
      else if (Array.isArray(data?.detail) && data.detail[0]?.msg) detail = data.detail[0].msg;
    } catch {
      if (res.status === 429) detail = "Too many checks in a short time. Please wait a minute.";
    }
    throw new Error(detail);
  }
  return res.json() as Promise<T>;
}

export const api = {
  health: () => request<HealthStatus>("/api/health"),
  demos: () => request<{ items: DemoSummary[] }>("/api/demos"),
  analyze: (body: { text?: string; url?: string; demo_id?: string }) =>
    request<Analysis>("/api/analyze", { method: "POST", body: JSON.stringify(body) }),
  analyzeUrl: (url: string) =>
    request<Analysis>("/api/analyze/url", { method: "POST", body: JSON.stringify({ url }) }),
  analyzeImage: async (file: File, caption?: string) => {
    const form = new FormData();
    form.append("file", file);
    if (caption) form.append("caption", caption);
    return request<Analysis>("/api/analyze/image", { method: "POST", body: form });
  },
  getAnalysis: (id: string) => request<Analysis>(`/api/analysis/${id}`),
  history: () => request<HistoryItem[]>("/api/history"),
  learn: () => request<{ modules: LearnModule[] }>("/api/learn"),
};

export const VERDICT_META: Record<
  string,
  { label: string; short: string; tone: "good" | "warn" | "bad" | "neutral"; emoji: string }
> = {
  likely_reliable: { label: "Likely Reliable", short: "Reliable", tone: "good", emoji: "✓" },
  needs_verification: { label: "Needs Verification", short: "Verify", tone: "neutral", emoji: "•" },
  potentially_misleading: { label: "Potentially Misleading", short: "Misleading", tone: "warn", emoji: "!" },
  likely_false: { label: "Likely False", short: "False", tone: "bad", emoji: "×" },
  supported: { label: "Supported", short: "Supported", tone: "good", emoji: "✓" },
  partially_supported: { label: "Partially Supported", short: "Partial", tone: "neutral", emoji: "•" },
  unverified: { label: "Unverified", short: "Unverified", tone: "neutral", emoji: "•" },
  misleading: { label: "Misleading", short: "Misleading", tone: "warn", emoji: "!" },
  false: { label: "False", short: "False", tone: "bad", emoji: "×" },
};

export const RECO_META: Record<string, { title: string; tone: "good" | "warn" | "bad" }> = {
  safe_to_share: { title: "Safe to share", tone: "good" },
  verify_before_sharing: { title: "Verify before sharing", tone: "warn" },
  do_not_share: { title: "Do not share", tone: "bad" },
};
