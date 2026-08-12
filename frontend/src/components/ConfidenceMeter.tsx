export function ConfidenceMeter({
  value,
  label = "Confidence",
  tone = "neutral",
}: {
  value: number;
  label?: string;
  tone?: "good" | "warn" | "bad" | "neutral";
}) {
  const color =
    tone === "good" ? "#0f8f82" : tone === "bad" ? "#b42318" : tone === "warn" ? "#c9862a" : "#2a4060";
  return (
    <div className="flex items-center gap-4">
      <div
        className="meter relative grid h-20 w-20 place-items-center rounded-full"
        style={{ ["--p" as string]: value, ["--meter" as string]: color }}
        role="img"
        aria-label={`${label} ${value} percent`}
      >
        <div className="grid h-[62px] w-[62px] place-items-center rounded-full bg-white">
          <span className="font-display text-xl text-ink-900">{value}%</span>
        </div>
      </div>
      <div>
        <p className="text-xs uppercase tracking-[0.16em] text-ink-400">{label}</p>
        <p className="mt-0.5 text-sm text-ink-700">Based on available evidence, not certainty.</p>
      </div>
    </div>
  );
}
