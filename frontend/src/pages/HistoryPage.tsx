import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { VerdictBadge } from "../components/VerdictBadge";
import { api } from "../lib/api";
import type { HistoryItem } from "../lib/types";

export function HistoryPage() {
  const [items, setItems] = useState<HistoryItem[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .history()
      .then(setItems)
      .catch((err: Error) => setError(err.message));
  }, []);

  return (
    <div className="mx-auto max-w-6xl px-4 py-12 sm:px-6">
      <p className="text-xs uppercase tracking-[0.18em] text-teal-700">Your checks</p>
      <h1 className="mt-2 font-display text-4xl">History</h1>
      <p className="mt-3 max-w-2xl text-ink-600">
        Stored on this device’s session. Open any previous analysis to see the full
        claim breakdown and evidence.
      </p>

      {error && <p className="mt-6 text-sm text-rose-600">{error}</p>}

      {items && items.length === 0 && (
        <div className="mt-10 rounded-3xl border border-dashed border-ink-900/15 bg-white p-10 text-center">
          <p className="font-display text-2xl">No checks yet</p>
          <p className="mt-2 text-sm text-ink-500">Run a live check or try a demo analysis.</p>
          <Link
            to="/"
            className="mt-5 inline-block rounded-full bg-ink-900 px-5 py-2 text-sm text-paper-50"
          >
            Check information
          </Link>
        </div>
      )}

      {items && items.length > 0 && (
        <div className="mt-8 overflow-hidden rounded-3xl border border-ink-900/8 bg-white shadow-card">
          <div className="overflow-x-auto">
            <table className="w-full min-w-[720px] text-left text-sm">
              <thead className="bg-paper-50 text-xs uppercase tracking-[0.12em] text-ink-400">
                <tr>
                  <th className="px-5 py-3 font-medium">Date</th>
                  <th className="px-5 py-3 font-medium">Claim</th>
                  <th className="px-5 py-3 font-medium">Verdict</th>
                  <th className="px-5 py-3 font-medium">Confidence</th>
                  <th className="px-5 py-3 font-medium">Source</th>
                  <th className="px-5 py-3 font-medium">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-ink-900/5">
                {items.map((row) => (
                  <tr key={row.id} className="hover:bg-paper-50/80">
                    <td className="whitespace-nowrap px-5 py-3 text-ink-500">
                      {row.date ? new Date(row.date).toLocaleString() : "—"}
                    </td>
                    <td className="px-5 py-3">
                      <Link to={`/results/${row.id}`} className="font-medium text-ink-900 hover:underline">
                        {row.claim}
                      </Link>
                    </td>
                    <td className="px-5 py-3">
                      <VerdictBadge verdict={row.verdict} size="sm" />
                    </td>
                    <td className="px-5 py-3">{row.confidence}%</td>
                    <td className="px-5 py-3 capitalize text-ink-600">{row.source}</td>
                    <td className="px-5 py-3 capitalize text-ink-500">{row.status}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
