export function HowItWorksPage() {
  return (
    <div className="mx-auto max-w-3xl px-4 py-12 sm:px-6">
      <p className="text-xs uppercase tracking-[0.18em] text-teal-700">Method</p>
      <h1 className="mt-2 font-display text-4xl sm:text-5xl">How TruthLens works</h1>
      <div className="prose-truth mt-8 space-y-8 text-[17px] leading-relaxed text-ink-800">
        <section>
          <h2 className="font-display text-2xl text-ink-900">A pipeline, not a vibe check</h2>
          <p className="mt-2">
            The model never gets to invent a study and then “verify” it. Analysis
            happens in stages so that evidence and reasoning stay separate.
          </p>
          <ol className="mt-4 list-decimal space-y-2 pl-5">
            <li>You submit text, a URL, or a screenshot.</li>
            <li>Claims are extracted as standalone, checkable sentences.</li>
            <li>An evidence service searches public references (for example Wikipedia and DuckDuckGo abstracts).</li>
            <li>Gemini reads your content <em>together with</em> those retrieved sources.</li>
            <li>The API validates the JSON and stores a structured result you can reopen later.</li>
          </ol>
        </section>
        <section>
          <h2 className="font-display text-2xl text-ink-900">What we will not say</h2>
          <p className="mt-2">
            We do not say “this is definitely fake.” We say whether available evidence
            supports, stretches, or contradicts the wording — and we keep confidence
            honest when the record is thin.
          </p>
        </section>
        <section>
          <h2 className="font-display text-2xl text-ink-900">Built for a future extension</h2>
          <p className="mt-2">
            The same <code className="rounded bg-paper-200 px-1.5 py-0.5 text-sm">POST /api/analyze</code>{" "}
            endpoint accepts highlighted text, a page URL, and optional page context.
            A browser extension can call it with{" "}
            <code className="rounded bg-paper-200 px-1.5 py-0.5 text-sm">extension: true</code> without a
            new backend.
          </p>
        </section>
        <section>
          <h2 className="font-display text-2xl text-ink-900">Demo mode</h2>
          <p className="mt-2">
            If no Gemini API key is configured, TruthLens still runs. Three curated
            analyses — reliable, misleading, and false — are available from the home
            page so anyone can evaluate the product.
          </p>
        </section>
      </div>
    </div>
  );
}
