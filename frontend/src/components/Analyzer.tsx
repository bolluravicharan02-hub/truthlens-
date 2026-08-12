import { FormEvent, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../lib/api";
import type { DemoSummary } from "../lib/types";

type Tab = "text" | "url" | "image";

export function Analyzer({
  demos = [],
  gemini = false,
}: {
  demos?: DemoSummary[];
  gemini?: boolean;
}) {
  const navigate = useNavigate();
  const [tab, setTab] = useState<Tab>("text");
  const [text, setText] = useState("");
  const [url, setUrl] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [caption, setCaption] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [stage, setStage] = useState("");
  const fileRef = useRef<HTMLInputElement>(null);

  async function run(fn: () => Promise<{ id: string }>) {
    setError(null);
    setBusy(true);
    setStage("Reading the submission…");
    const stages = [
      "Extracting checkable claims…",
      "Searching trustworthy sources…",
      "Weighing evidence…",
      "Writing a plain-language explanation…",
    ];
    let i = 0;
    const timer = window.setInterval(() => {
      setStage(stages[i % stages.length]);
      i += 1;
    }, 1100);
    try {
      const result = await fn();
      navigate(`/results/${result.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong.");
    } finally {
      window.clearInterval(timer);
      setBusy(false);
      setStage("");
    }
  }

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    if (tab === "text") {
      if (!text.trim()) {
        setError("Paste a claim, headline, or post to check.");
        return;
      }
      void run(() => api.analyze({ text }));
    } else if (tab === "url") {
      if (!url.trim()) {
        setError("Enter a website URL to check.");
        return;
      }
      void run(() => api.analyzeUrl(url.trim()));
    } else {
      if (!file) {
        setError("Choose a screenshot or image that contains text.");
        return;
      }
      void run(() => api.analyzeImage(file, caption));
    }
  }

  return (
    <section id="check" className="relative">
      <div className="rounded-3xl border border-ink-900/8 bg-white/90 p-4 shadow-lift sm:p-7">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <div className="inline-flex rounded-full bg-paper-100 p-1 text-sm">
            {(
              [
                ["text", "Paste text"],
                ["url", "Enter a URL"],
                ["image", "Upload image"],
              ] as const
            ).map(([id, label]) => (
              <button
                key={id}
                type="button"
                onClick={() => {
                  setTab(id);
                  setError(null);
                }}
                className={`rounded-full px-3.5 py-1.5 transition ${
                  tab === id ? "bg-ink-900 text-paper-50 shadow-sm" : "text-ink-700 hover:text-ink-900"
                }`}
              >
                {label}
              </button>
            ))}
          </div>
          <p className="text-xs text-ink-400">
            {gemini ? "Live Gemini analysis is on" : "Demo mode · add GEMINI_API_KEY for live checks"}
          </p>
        </div>

        <form onSubmit={onSubmit} className="space-y-4">
          {tab === "text" && (
            <label className="block">
              <span className="sr-only">Claim or article</span>
              <textarea
                value={text}
                onChange={(e) => setText(e.target.value)}
                rows={7}
                placeholder="Paste a claim, news article, social media post, or URL…"
                className="focus-ring w-full resize-y rounded-2xl border border-ink-900/10 bg-paper-50 px-4 py-3 text-[15px] leading-relaxed text-ink-900 placeholder:text-ink-400"
              />
            </label>
          )}

          {tab === "url" && (
            <label className="block">
              <span className="sr-only">URL</span>
              <input
                type="url"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                placeholder="https://example.com/article"
                className="focus-ring w-full rounded-2xl border border-ink-900/10 bg-paper-50 px-4 py-3.5 text-[15px] text-ink-900 placeholder:text-ink-400"
              />
              <p className="mt-2 text-xs text-ink-400">
                We’ll fetch the page, extract the readable text, and check the claims — not just the domain.
              </p>
            </label>
          )}

          {tab === "image" && (
            <div className="space-y-3">
              <button
                type="button"
                onClick={() => fileRef.current?.click()}
                className="focus-ring flex w-full flex-col items-center justify-center rounded-2xl border border-dashed border-ink-900/20 bg-paper-50 px-4 py-10 text-center hover:border-teal-600/40"
              >
                <span className="font-medium text-ink-800">
                  {file ? file.name : "Drop a screenshot, or click to browse"}
                </span>
                <span className="mt-1 text-xs text-ink-400">JPG, PNG, WEBP or GIF · up to 8 MB</span>
              </button>
              <input
                ref={fileRef}
                type="file"
                accept="image/jpeg,image/png,image/webp,image/gif"
                className="hidden"
                onChange={(e) => setFile(e.target.files?.[0] ?? null)}
              />
              <input
                value={caption}
                onChange={(e) => setCaption(e.target.value)}
                placeholder="Optional: paste the text if the image is hard to read"
                className="focus-ring w-full rounded-2xl border border-ink-900/10 bg-paper-50 px-4 py-3 text-sm"
              />
            </div>
          )}

          {error && (
            <div className="rounded-xl border border-rose-500/20 bg-rose-500/5 px-3.5 py-2.5 text-sm text-rose-600">
              {error}
            </div>
          )}

          <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
            <button
              type="submit"
              disabled={busy}
              className="focus-ring inline-flex items-center justify-center rounded-full bg-teal-600 px-6 py-3 text-sm font-semibold text-white shadow-sm hover:bg-teal-700 disabled:cursor-wait disabled:opacity-70"
            >
              {busy ? "Checking…" : "Check Information"}
            </button>
            <p className="text-xs text-ink-400">
              We do not claim absolute truth. Results are evidence-informed guidance.
            </p>
          </div>
        </form>

        {busy && (
          <div className="mt-6 rounded-2xl bg-ink-950 px-5 py-4 text-paper-50">
            <div className="mb-3 flex items-end gap-1.5">
              {[0, 1, 2, 3, 4].map((n) => (
                <span
                  key={n}
                  className="scan-bar h-6 w-1.5 rounded-full bg-teal-500"
                  style={{ animationDelay: `${n * 0.1}s` }}
                />
              ))}
            </div>
            <p className="font-display text-lg">Looking closely.</p>
            <p className="mt-1 text-sm text-paper-200/70">{stage}</p>
          </div>
        )}

        {demos.length > 0 && (
          <div className="mt-8 border-t border-ink-900/8 pt-6">
            <div className="mb-3 flex items-baseline justify-between">
              <h3 className="font-display text-lg text-ink-900">Try a demo analysis</h3>
              <span className="text-xs text-ink-400">Three finished cases · no API key needed</span>
            </div>
            <div className="grid gap-3 md:grid-cols-3">
              {demos.map((demo) => (
                <button
                  key={demo.id}
                  type="button"
                  disabled={busy}
                  onClick={() => void run(() => api.analyze({ demo_id: demo.id }))}
                  className="focus-ring rounded-2xl border border-ink-900/8 bg-paper-50 p-4 text-left hover:border-teal-600/30 hover:shadow-card"
                >
                  <p className="text-xs uppercase tracking-[0.14em] text-ink-400">{demo.title}</p>
                  <p className="mt-1.5 text-sm leading-snug text-ink-800">{demo.teaser}</p>
                </button>
              ))}
            </div>
          </div>
        )}
      </div>
    </section>
  );
}
