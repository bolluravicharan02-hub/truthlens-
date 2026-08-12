import { VERDICT_META } from "../lib/api";

const toneClass = {
  good: "bg-teal-50 text-teal-700 ring-teal-600/15",
  warn: "bg-amber-500/10 text-amber-600 ring-amber-600/20",
  bad: "bg-rose-500/10 text-rose-600 ring-rose-500/20",
  neutral: "bg-ink-900/5 text-ink-700 ring-ink-900/10",
};

export function VerdictBadge({
  verdict,
  size = "md",
}: {
  verdict: string;
  size?: "sm" | "md" | "lg";
}) {
  const meta = VERDICT_META[verdict] ?? {
    label: verdict.replaceAll("_", " "),
    tone: "neutral" as const,
    emoji: "•",
    short: verdict,
  };
  const pad = size === "lg" ? "px-4 py-2 text-base" : size === "sm" ? "px-2 py-0.5 text-xs" : "px-3 py-1 text-sm";
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full font-medium ring-1 ring-inset ${toneClass[meta.tone]} ${pad}`}
    >
      <span aria-hidden className="font-display">
        {meta.emoji}
      </span>
      {meta.label}
    </span>
  );
}

export function toneBorder(verdict: string) {
  const meta = VERDICT_META[verdict];
  if (!meta) return "border-ink-900/10";
  if (meta.tone === "good") return "border-teal-600/30";
  if (meta.tone === "warn") return "border-amber-500/40";
  if (meta.tone === "bad") return "border-rose-500/35";
  return "border-ink-900/15";
}
