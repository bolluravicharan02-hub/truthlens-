import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { ResultsView } from "../components/ResultsView";
import { api } from "../lib/api";
import type { Analysis } from "../lib/types";

export function ResultsPage() {
  const { id } = useParams();
  const [data, setData] = useState<Analysis | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;
    setData(null);
    setError(null);
    api
      .getAnalysis(id)
      .then(setData)
      .catch((err: Error) => setError(err.message));
  }, [id]);

  return (
    <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6">
      <div className="mb-6 flex items-center justify-between gap-3">
        <Link to="/" className="text-sm text-ink-500 hover:text-ink-900">
          ← New check
        </Link>
        <Link to="/history" className="text-sm text-ink-500 hover:text-ink-900">
          Open history
        </Link>
      </div>
      {error && (
        <div className="rounded-2xl border border-rose-500/20 bg-rose-500/5 p-6 text-rose-600">
          {error}
        </div>
      )}
      {!error && !data && (
        <div className="rounded-3xl border border-ink-900/8 bg-white p-10 text-ink-500">
          Loading the analysis…
        </div>
      )}
      {data && <ResultsView data={data} />}
    </div>
  );
}
