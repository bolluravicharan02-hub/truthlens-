import { useEffect, useState } from "react";
import { api } from "../lib/api";
import type { LearnModule } from "../lib/types";

const fallback: LearnModule[] = [
  {
    id: "clickbait",
    title: "Clickbait",
    hook: "Curiosity first, facts later.",
    summary: "Headlines that withhold the point are designed to travel — not to inform.",
    tells: ["You won’t believe…", "Share before they take this down"],
    check: "Read past the headline. If the article never delivers, it was bait.",
  },
];

export function LearnPage() {
  const [modules, setModules] = useState<LearnModule[]>(fallback);
  const [open, setOpen] = useState<string | null>(null);

  useEffect(() => {
    api
      .learn()
      .then((r) => setModules(r.modules))
      .catch(() => undefined);
  }, []);

  return (
    <div className="mx-auto max-w-6xl px-4 py-12 sm:px-6">
      <p className="text-xs uppercase tracking-[0.18em] text-teal-700">A short field guide</p>
      <h1 className="mt-2 max-w-3xl font-display text-4xl leading-tight sm:text-5xl">
        Learn to spot misinformation
      </h1>
      <p className="mt-4 max-w-2xl text-lg text-ink-600">
        Tools help. Habits help more. Tap a card, learn the tell, and practice the
        one check that usually breaks the spell.
      </p>

      <div className="mt-10 grid gap-4 sm:grid-cols-2">
        {modules.map((m, idx) => {
          const active = open === m.id;
          return (
            <button
              key={m.id}
              type="button"
              onClick={() => setOpen(active ? null : m.id)}
              className={`rounded-3xl border p-6 text-left shadow-card transition ${
                active ? "border-teal-600/30 bg-white" : "border-ink-900/8 bg-white hover:border-ink-900/15"
              }`}
            >
              <p className="text-xs uppercase tracking-[0.16em] text-ink-400">
                {String(idx + 1).padStart(2, "0")}
              </p>
              <h2 className="mt-2 font-display text-2xl">{m.title}</h2>
              <p className="mt-1 text-teal-700">{m.hook}</p>
              <p className="mt-3 text-sm leading-relaxed text-ink-700">{m.summary}</p>
              {active && (
                <div className="mt-4 space-y-3 border-t border-ink-900/8 pt-4">
                  <p className="text-xs uppercase tracking-[0.14em] text-ink-400">Common tells</p>
                  <ul className="flex flex-wrap gap-2">
                    {m.tells.map((t) => (
                      <li key={t} className="rounded-full bg-paper-100 px-3 py-1 text-sm text-ink-700">
                        {t}
                      </li>
                    ))}
                  </ul>
                  <p className="text-sm text-ink-800">
                    <span className="font-medium">The check: </span>
                    {m.check}
                  </p>
                </div>
              )}
              <p className="mt-4 text-xs text-ink-400">{active ? "Hide details" : "Show the check →"}</p>
            </button>
          );
        })}
      </div>
    </div>
  );
}
