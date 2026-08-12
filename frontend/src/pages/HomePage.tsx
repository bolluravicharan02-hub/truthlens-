import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Analyzer } from "../components/Analyzer";
import { api } from "../lib/api";
import type { DemoSummary, HealthStatus } from "../lib/types";

const steps = [
  { n: "01", t: "Submit", d: "Paste text, drop a URL, or upload a screenshot." },
  { n: "02", t: "Extract", d: "We pull out the checkable claims — not the vibes." },
  { n: "03", t: "Retrieve", d: "Evidence comes from a search layer, never from the model’s memory." },
  { n: "04", t: "Explain", d: "You get a verdict, a confidence score, and language you can actually use." },
];

export function HomePage() {
  const [demos, setDemos] = useState<DemoSummary[]>([]);
  const [health, setHealth] = useState<HealthStatus | null>(null);

  useEffect(() => {
    api.demos().then((r) => setDemos(r.items)).catch(() => undefined);
    api.health().then(setHealth).catch(() => undefined);
  }, []);

  return (
    <div>
      <section className="grain relative overflow-hidden">
        <div className="mx-auto max-w-6xl px-4 pb-8 pt-14 sm:px-6 sm:pt-20">
          <p className="rise text-xs uppercase tracking-[0.22em] text-teal-700">TruthLens</p>
          <h1 className="rise rise-d1 mt-3 max-w-3xl font-display text-4xl leading-[1.08] text-ink-900 sm:text-6xl">
            Know what’s real before you share.
          </h1>
          <p className="rise rise-d2 mt-5 max-w-2xl text-lg leading-relaxed text-ink-700 sm:text-xl">
            AI-powered verification that helps you understand claims, detect
            misleading information, and make better decisions online.
          </p>
          <div className="rise rise-d3 mt-8 flex flex-wrap gap-3">
            <a
              href="#check"
              className="focus-ring rounded-full bg-ink-900 px-5 py-2.5 text-sm font-medium text-paper-50 hover:bg-ink-800"
            >
              Check Information
            </a>
            <Link
              to="/how-it-works"
              className="focus-ring rounded-full border border-ink-900/15 px-5 py-2.5 text-sm font-medium text-ink-800 hover:bg-white"
            >
              How It Works
            </Link>
          </div>
        </div>
      </section>

      <div className="mx-auto max-w-6xl px-4 pb-20 sm:px-6">
        <Analyzer demos={demos} gemini={Boolean(health?.gemini)} />

        <div className="mt-16 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {steps.map((s) => (
            <div key={s.n} className="rounded-2xl border border-ink-900/8 bg-white p-5 shadow-card">
              <p className="font-display text-sm text-teal-700">{s.n}</p>
              <p className="mt-2 font-display text-xl">{s.t}</p>
              <p className="mt-1.5 text-sm leading-relaxed text-ink-600">{s.d}</p>
            </div>
          ))}
        </div>

        <section className="mt-20 grid items-center gap-10 lg:grid-cols-2">
          <div>
            <p className="text-xs uppercase tracking-[0.18em] text-ink-400">A careful product</p>
            <h2 className="mt-2 font-display text-3xl sm:text-4xl">Not a lie detector. A reading companion.</h2>
            <p className="mt-4 text-ink-700 leading-relaxed">
              Most “fake news” tools shout TRUE or FAKE. That is usually the wrong shape
              for the problem. Headlines exaggerate. Studies are correlational. Quotes
              lose their paragraph. TruthLens names the claim, finds evidence, and tells
              you how far the wording traveled from the source.
            </p>
            <Link to="/learn" className="mt-5 inline-block text-sm font-medium text-teal-700 hover:underline">
              Learn to spot misinformation →
            </Link>
          </div>
          <div className="grid gap-3">
            {[
              ["Fact", "A checkable statement that evidence can support or contradict."],
              ["Opinion", "A value judgment. We will not grade it as true or false."],
              ["Misleading", "A kernel of truth stretched past what the evidence says."],
              ["Unverified", "We could not find enough high-quality evidence yet."],
            ].map(([t, d]) => (
              <div key={t} className="rounded-2xl bg-ink-950 px-5 py-4 text-paper-50">
                <p className="font-display text-lg">{t}</p>
                <p className="mt-1 text-sm text-paper-200/70">{d}</p>
              </div>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
}
