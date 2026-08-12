export function Logo({ className = "" }: { className?: string }) {
  return (
    <span className={`inline-flex items-center gap-2.5 ${className}`}>
      <svg width="28" height="28" viewBox="0 0 64 64" fill="none" aria-hidden>
        <rect width="64" height="64" rx="16" fill="#122033" />
        <circle cx="28" cy="28" r="14" stroke="#E8DFD0" strokeWidth="4" />
        <path d="M38 38 L50 50" stroke="#0F8F82" strokeWidth="5" strokeLinecap="round" />
        <path
          d="M22 28 L26.5 32.5 L35 23"
          stroke="#0F8F82"
          strokeWidth="3.2"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>
      <span className="font-display text-[1.15rem] tracking-tight text-ink-900">
        TruthLens
      </span>
    </span>
  );
}
