import type { Analysis } from "../lib/types";
import { RECO_META, VERDICT_META } from "../lib/api";
import { ConfidenceMeter } from "./ConfidenceMeter";
import { VerdictBadge, toneBorder } from "./VerdictBadge";

export function ResultsView({ data }: { data: Analysis }) {
  const tone = VERDICT_META[data.overall_verdict]?.tone ?? "neutral";
  const reco = RECO_META[data.recommendation];

  return (
    <div className="space-y-8">
      <section
        className={`overflow-hidden rounded-3xl border bg-white shadow-card ${toneBorder(data.overall_verdict)}`}
      >
        <div className="grid gap-6 p-6 sm:p-8 lg:grid-cols-[1.3fr_0.7fr]">
          <div>
            <p className="text-xs uppercase tracking-[0.18em] text-ink-400">Overall verdict</p>
            <div className="mt-3 flex flex-wrap items-center gap-3">
              <VerdictBadge verdict={data.overall_verdict} size="lg" />
              {data.demo && (
                <span className="rounded-full bg-paper-100 px-2.5 py-1 text-xs text-ink-500">
                  Sample analysis
                </span>
              )}
            </div>
            <h1 className="mt-4 font-display text-3xl leading-tight text-ink-900 sm:text-[2.1rem]">
              {data.summary}
            </h1>
            <div className="mt-5 flex flex-wrap gap-2 text-sm">
              <MetaChip label="Risk" value={data.risk_level} />
              <MetaChip label="Kind" value={data.content_type.replaceAll("_", " ")} />
              <MetaChip label="Input" value={data.input_type} />
            </div>
          </div>
          <div className="rounded-2xl bg-paper-50 p-5">
            <ConfidenceMeter value={data.confidence} tone={tone} />
            <div className="mt-5 border-t border-ink-900/8 pt-4">
              <p className="text-xs uppercase tracking-[0.16em] text-ink-400">Should I share this?</p>
              <p
                className={`mt-2 font-display text-2xl ${
                  reco?.tone === "good"
                    ? "text-teal-700"
                    : reco?.tone === "bad"
                      ? "text-rose-600"
                      : "text-amber-600"
                }`}
              >
                {reco?.tone === "good" ? "🟢" : reco?.tone === "bad" ? "🔴" : "🟡"} {reco?.title}
              </p>
              <p className="mt-2 text-sm leading-relaxed text-ink-700">{data.recommendation_text}</p>
            </div>
          </div>
        </div>
        {data.input_preview && (
          <blockquote className="border-t border-ink-900/5 bg-paper-50/80 px-6 py-4 text-sm italic text-ink-700 sm:px-8">
            “{data.input_preview}”
            {data.source_url && (
              <a
                href={data.source_url}
                className="mt-1 block not-italic text-teal-700 hover:underline"
                target="_blank"
                rel="noreferrer"
              >
                {data.source_title || data.source_url}
              </a>
            )}
          </blockquote>
        )}
      </section>

      {data.claims.length > 0 && (
        <section className="rounded-3xl border border-ink-900/8 bg-white p-6 shadow-card sm:p-8">
          <h2 className="font-display text-2xl">Claim breakdown</h2>
          <p className="mt-1 text-sm text-ink-500">Each factual statement, classified on its own.</p>
          <div className="mt-5 overflow-x-auto">
            <table className="w-full min-w-[520px] text-left text-sm">
              <thead className="text-xs uppercase tracking-[0.12em] text-ink-400">
                <tr>
                  <th className="pb-3 pr-4 font-medium">Claim</th>
                  <th className="pb-3 pr-4 font-medium">Verdict</th>
                  <th className="pb-3 font-medium">Confidence</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-ink-900/5">
                {data.claims.map((c, i) => (
                  <tr key={i}>
                    <td className="py-3 pr-4 align-top text-ink-800">{c.claim}</td>
                    <td className="py-3 pr-4 align-top">
                      <VerdictBadge verdict={c.verdict} size="sm" />
                    </td>
                    <td className="py-3 align-top font-medium">{c.confidence}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {data.explanations.length > 0 && (
        <section className="rounded-3xl border border-ink-900/8 bg-white p-6 shadow-card sm:p-8">
          <h2 className="font-display text-2xl">Why we think this</h2>
          <ol className="mt-5 space-y-3">
            {data.explanations.map((item, i) => (
              <li key={i} className="flex gap-3 text-sm leading-relaxed text-ink-800">
                <span className="mt-0.5 grid h-6 w-6 shrink-0 place-items-center rounded-full bg-ink-900 text-xs text-paper-50">
                  {i + 1}
                </span>
                {item}
              </li>
            ))}
          </ol>
        </section>
      )}

      {data.manipulation_signals.length > 0 && (
        <section className="rounded-3xl border border-amber-500/20 bg-amber-500/[0.04] p-6 sm:p-8">
          <h2 className="font-display text-2xl text-ink-900">Manipulation signals</h2>
          <div className="mt-4 flex flex-wrap gap-2">
            {data.manipulation_signals.map((s) => (
              <span
                key={s}
                className="rounded-full bg-white px-3 py-1.5 text-sm text-amber-700 ring-1 ring-amber-600/20"
              >
                {s}
              </span>
            ))}
          </div>
        </section>
      )}

      <section className="space-y-5">
        <h2 className="font-display text-2xl">Evidence</h2>
        {data.claims.map((claim, i) => (
          <article key={i} className="rounded-3xl border border-ink-900/8 bg-white p-6 shadow-card">
            <p className="text-xs uppercase tracking-[0.14em] text-ink-400">Claim {i + 1}</p>
            <p className="mt-1 font-medium text-ink-900">{claim.claim}</p>
            <p className="mt-3 text-sm leading-relaxed text-ink-700">{claim.explanation}</p>
            <div className="mt-5 grid gap-4 md:grid-cols-2">
              <EvidenceCol title="Supporting" empty="No supporting sources were retrieved." items={claim.supporting_sources} />
              <EvidenceCol
                title="Contradicting"
                empty="No contradicting sources were retrieved."
                items={claim.contradicting_sources}
                contradict
              />
            </div>
          </article>
        ))}
      </section>

      {data.source_reliability && (
        <section className="rounded-3xl border border-ink-900/8 bg-white p-6 shadow-card sm:p-8">
          <h2 className="font-display text-2xl">Source reliability</h2>
          <div className="mt-5 grid gap-6 md:grid-cols-[160px_1fr]">
            <div>
              <p className="font-display text-5xl text-ink-900">{data.source_reliability.reliability_score}</p>
              <p className="text-xs uppercase tracking-[0.14em] text-ink-400">Reliability</p>
            </div>
            <dl className="grid grid-cols-2 gap-3 text-sm">
              <Fact k="Source" v={data.source_reliability.name} />
              <Fact k="Domain" v={data.source_reliability.domain || "—"} />
              <Fact k="Reputation" v={data.source_reliability.reputation} />
              <Fact k="Transparency" v={data.source_reliability.transparency} />
              <Fact k="Citations" v={data.source_reliability.citations} />
              <Fact k="Author info" v={data.source_reliability.author_information} />
              <Fact k="Publication date" v={data.source_reliability.publication_date} />
              <Fact k="Originality" v={data.source_reliability.originality} />
            </dl>
          </div>
          <p className="mt-4 text-sm text-ink-600">{data.source_reliability.notes}</p>
        </section>
      )}

      <p className="rounded-2xl bg-ink-950 px-5 py-4 text-sm leading-relaxed text-paper-200/80">
        {data.disclaimer}
      </p>
    </div>
  );
}

function MetaChip({ label, value }: { label: string; value: string }) {
  return (
    <span className="rounded-full bg-paper-100 px-3 py-1 text-ink-700">
      <span className="text-ink-400">{label} · </span>
      <span className="capitalize">{value}</span>
    </span>
  );
}

function Fact({ k, v }: { k: string; v: string }) {
  return (
    <div className="rounded-xl bg-paper-50 px-3 py-2">
      <dt className="text-xs text-ink-400">{k}</dt>
      <dd className="capitalize text-ink-800">{v}</dd>
    </div>
  );
}

function EvidenceCol({
  title,
  empty,
  items,
  contradict = false,
}: {
  title: string;
  empty: string;
  items: Analysis["claims"][number]["supporting_sources"];
  contradict?: boolean;
}) {
  return (
    <div>
      <p className={`text-xs font-medium uppercase tracking-[0.14em] ${contradict ? "text-rose-600" : "text-teal-700"}`}>
        {title} evidence
      </p>
      {items.length === 0 ? (
        <p className="mt-2 text-sm text-ink-400">{empty}</p>
      ) : (
        <ul className="mt-2 space-y-3">
          {items.map((s, i) => (
            <li key={i} className="rounded-xl border border-ink-900/8 p-3">
              <p className="text-sm font-medium text-ink-900">{s.title}</p>
              <p className="mt-0.5 text-xs text-ink-400">
                {s.publisher}
                {s.published_at ? ` · ${s.published_at}` : ""}
                {typeof s.credibility_score === "number" ? ` · trust ${Math.round(s.credibility_score)}` : ""}
              </p>
              {s.summary && <p className="mt-2 text-sm text-ink-700">{s.summary}</p>}
              {s.url && (
                <a
                  href={s.url}
                  target="_blank"
                  rel="noreferrer"
                  className="mt-2 inline-block text-xs text-teal-700 hover:underline"
                >
                  Open source
                </a>
              )}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
